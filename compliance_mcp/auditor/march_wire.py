"""Run a scoped booked-March audit without exposing case facts or messages."""
from datetime import date
import importlib
from compliance_common import review_wire
from .rules import evaluate_auditor


def audit_booked_march(request, dispatched):
    """Audit successfully dispatched domains in an already validated request.

    Returns only rule IDs, outcomes, agent names and skipped check IDs. The caller
    must validate the request and dispatch it in the same operation. This helper
    binds their release and input digests again. It returns the native decision
    digest but no native messages, case facts or evidence references.
    """
    if request.get('stage') != 'booked':
        return {'state': 'not_run', 'agents_reviewed': [], 'agents_missing': [], 'checks_not_run': [], 'rules': []}
    try:
        day = date.fromisoformat(request['as_of'][:10])
    except (ValueError, TypeError, KeyError):
        raise ValueError('invalid audit date') from None
    if not date(2027, 3, 1) <= day < date(2027, 4, 1):
        return {'state': 'not_run', 'agents_reviewed': [], 'agents_missing': [], 'checks_not_run': [], 'rules': []}
    if any(request.get(k) != dispatched.get(k) for k in ('bundle_digest', 'config_digest', 'input_digest')):
        raise ValueError('dispatch identity mismatch')
    entries, items = request['cases'], dispatched['domains']
    if ([e['domain'] for e in entries] != list(review_wire.DOMAIN_KEYS)
            or [e['domain'] for e in items] != list(review_wire.DOMAIN_KEYS)):
        raise ValueError('dispatch directory mismatch')

    prepared = prepare_auditor_inputs(request, dispatched)
    if not any(item['state'] == 'evaluated' for item in prepared['dispositions']):
        return {'state': 'not_run', 'agents_reviewed': [], 'agents_missing': [], 'checks_not_run': [], 'rules': []}
    arguments = prepared['arguments']
    record = evaluate_auditor(arguments['case'])
    audit = record['auditor_evaluation']
    # Only code-owned IDs and outcomes leave this function. Comparison messages
    # can contain loan facts and are deliberately not returned.
    rules = [{'rule_id': r['rule_id'], 'outcome': r['outcome']} for r in record['rule_results']]
    state = {'Compliant': 'satisfied', 'Non-Compliant': 'not_satisfied', 'Potential Issue': 'review_required',
             'Not Applicable': 'not_applicable', 'Unable To Determine': 'unable_to_determine'}[record['compliance_result']]
    agents_rule = [r for r in record['rule_results'] if r['rule_id'] == 'AUD-AGENTS']
    if len(agents_rule) != 1:
        raise ValueError('missing auditor agents rule')
    # Preserve the established single-sibling envelope. With multiple real
    # siblings, expose the actual safe native IDs through catalog validation.
    emitted = [r for r in record['rule_results'] if r['rule_id'] != 'AUD-AUTHORITY']
    decision = {'decision_id': record['decision_id'], 'evaluator': {k: record['evaluator'][k] for k in ('name', 'version')},
                'rule_pack': {k: record['rule_pack'][k] for k in ('id', 'version')},
                'compliance_result': record['compliance_result'],
                'rule_results': [{k: r[k] for k in ('rule_id', 'outcome', 'basis')} for r in emitted]}
    return {'state': state, 'agents_reviewed': audit['agents_reviewed'], 'agents_missing': audit['agents_missing'],
            'checks_not_run': sorted({c['check'] for c in audit['checks_not_run']}), 'rules': rules,
            'decision': decision}

def prepare_auditor_inputs(request, dispatched):
    """Prepare assembled siblings and sanitized per-domain failure records.

    The caller owns request validation and dispatch in one operation. The audit
    adapter treats dictionaries without domain_determination as failed agents;
    these records also preserve the bounded reason for the joining caller.
    """
    from compliance_common.review import DispatchError
    from agent_prompts import AGENTS
    from compliance_common.assemble import assemble
    from compliance_common.narrative import deterministic_narrative
    from compliance_mcp.auditor.adapter import tool_arguments

    if any(request.get(key) != dispatched.get(key) for key in ('bundle_digest', 'config_digest', 'input_digest')):
        raise DispatchError('auditor dispatch identity mismatch')
    entries, items = request.get('cases'), dispatched.get('domains')
    if (not isinstance(entries, list) or not isinstance(items, list)
            or [entry.get('domain') for entry in entries] != list(review_wire.DOMAIN_KEYS)
            or [item.get('domain') for item in items] != list(review_wire.DOMAIN_KEYS)):
        raise DispatchError('auditor dispatch directory mismatch')
    safe_reasons = {'native_evaluation_failed', 'native_trace_active', 'native_release_mismatch',
                    'fractional_path_unproved', 'current_route_unproved', 'typed_ybs_evidence_unavailable',
                    'typed_ybs_policy_not_active', 'not_recorded', 'restricted', 'stale', 'ambiguous',
                    'unsupported', 'not_built', 'pending_event', 'different_scope'}
    results, loan, dispositions = {}, {'case_information': {'review_date': request['as_of'][:10]}}, []
    for entry, item in zip(entries, items):
        domain = entry['domain']
        if item.get('state') != 'evaluated' or entry.get('state') != 'ready':
            reason = item.get('reason')
            reason = reason if reason in safe_reasons else 'unsupported'
            if reason == 'native_evaluation_failed' and entry.get('state') == 'ready':
                results[domain] = {'state': 'unavailable', 'reason': reason}
            dispositions.append({'domain': domain, 'state': 'unavailable', 'reason': reason})
            continue
        decision = item.get('decision')
        if not isinstance(decision, dict) or decision.get('evaluator', {}).get('name') != domain:
            raise ValueError('native decision domain mismatch')
        try:
            adapter = importlib.import_module('compliance_mcp.' + domain + '.adapter')
            narrative = deterministic_narrative(decision, domain)
            results[domain] = assemble(AGENTS[domain], decision, {'narrative': narrative},
                                       adapter.extras(decision), case=entry['case'],
                                       narrative_source='deterministic')
            loan[domain + '_case'] = entry['case']
            dispositions.append({'domain': domain, 'state': 'evaluated'})
        except Exception:
            results[domain] = {'state': 'unavailable', 'reason': 'assembly_failed'}
            dispositions.append({'domain': domain, 'state': 'unavailable', 'reason': 'assembly_failed'})
    successful = {item['domain'] for item in dispositions if item['state'] == 'evaluated'}
    loan['evidence'] = [item for item in request['evidence'] if item['domain'] in successful]
    arguments, _ = tool_arguments({'loan_data': loan, 'agent_results': results})
    if arguments is None:
        raise DispatchError('auditor inputs unavailable')
    arguments['case']['expected_agents'] = [item['domain'] for item in dispositions if item['state'] != 'evaluated']
    return {'arguments': arguments, 'dispositions': dispositions}
