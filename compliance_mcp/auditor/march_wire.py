"""Run a scoped booked-March audit without exposing case facts or messages."""
from datetime import date

from compliance_common import review_wire
from .adapter import _audit_case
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
    results, cases = {}, {}
    for entry, item in zip(entries, items):
        if entry['state'] != 'ready' or item['state'] != 'evaluated':
            continue
        domain = entry['domain']
        decision = item['decision']
        if decision.get('evaluator', {}).get('name') != domain:
            raise ValueError('native decision domain mismatch')
        authorities = decision.get('authorities') or []
        results[domain] = {
            'classification': decision.get('final_classification'),
            'compliance_result': decision.get('compliance_result'),
            'decision_id': decision.get('decision_id'),
            'agent_version': decision.get('evaluator', {}).get('version'),
            'rules': [{k: row[k] for k in ('rule_id', 'outcome', 'basis') if k in row}
                      for row in decision.get('rule_results', [])],
            'missing_facts': decision.get('missing_facts', []),
            'evaluation': {k: decision.get('evaluation', {}).get(k) for k in ('rate_spread_computed', 'spread')
                           if k in decision.get('evaluation', {})},
            'authorities': [{k: a[k] for k in ('id', 'cite') if k in a} for a in authorities],
            'source_hashes': list(dict.fromkeys(a.get('source_sha256') for a in authorities)),
            'narrative': {}, 'validation_reasons': [],
        }
        cases[domain + '_case'] = _audit_case(domain + '_case', entry['case'])
    if not results:
        return {'state': 'not_run', 'agents_reviewed': [], 'agents_missing': [], 'checks_not_run': [], 'rules': []}
    # Scope evidence to the actual evaluated cases. Passing [] is deliberate: it
    # selects the scoped path even when no comparable evidence was supplied.
    evidence = [e for e in request['evidence'] if e['domain'] in results]
    record = evaluate_auditor({'review_date': day.isoformat(), 'results': results, 'cases': cases,
                               'comparison_evidence': evidence})
    audit = record['auditor_evaluation']
    # Only code-owned IDs and outcomes leave this function. Comparison messages
    # can contain loan facts and are deliberately not returned.
    rules = [{'rule_id': r['rule_id'], 'outcome': r['outcome']} for r in record['rule_results']]
    state = {'Compliant': 'satisfied', 'Non-Compliant': 'not_satisfied', 'Potential Issue': 'review_required',
             'Not Applicable': 'not_applicable', 'Unable To Determine': 'unable_to_determine'}[record['compliance_result']]
    agents_rule = [r for r in record['rule_results'] if r['rule_id'] == 'AUD-AGENTS']
    if len(agents_rule) != 1:
        raise ValueError('missing auditor agents rule')
    # Minimal native envelope for the caller's catalog projection and digest.
    decision = {'decision_id': record['decision_id'], 'evaluator': {k: record['evaluator'][k] for k in ('name', 'version')},
                'rule_pack': {k: record['rule_pack'][k] for k in ('id', 'version')},
                'compliance_result': record['compliance_result'],
                'rule_results': [{k: agents_rule[0][k] for k in ('rule_id', 'outcome', 'basis')}]}
    return {'state': state, 'agents_reviewed': audit['agents_reviewed'], 'agents_missing': audit['agents_missing'],
            'checks_not_run': sorted({c['check'] for c in audit['checks_not_run']}), 'rules': rules,
            'decision': decision}
