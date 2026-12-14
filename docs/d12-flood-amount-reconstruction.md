# D12 bounded flood amount reconstruction

`python scripts/fzd_amount_reconstruction.py` reads one canonical FZD case
from standard input and returns an **amount comparison only**. It is an offline
standalone diagnostic, not the normal FZD evaluator, an insurance finding, a
source-authentication act or a legal applicability determination. The existing
legacy evaluator, schemas, pack and protected tests are unchanged.

The dated diagnostic requires the pinned FZD pack window, a completed standard
form, recorded SFHA and NFIP availability, a specifically recorded in-force
NFIP policy for the transaction date, pledged contents, the loan balance, and
separate building and contents coverage and their separately supplied maximum
available amounts. All amounts are exact nonnegative cents. Unknown, zero,
ambiguous, private-policy, out-of-period or excessive-to-recorded-maximum
amounts are held; the diagnostic does not infer facts from missing evidence or
use one category as the other's stated coverage. Whether the supplied maximums
include insurable values, or the records are genuine and scoped to the same
property and transaction, remains the caller's responsibility.

For complete supported inputs it compares the total of the separately recorded
building and contents coverage with the lesser of the balance and the sum of
the separately recorded maximums. The synthetic test reproduces the FCA
example of $150,000 building plus $50,000 contents on $200,000 of credit; one
cent less in contents falls below that arithmetic threshold. The FCA guidance
requires a reasonable amount allocated to each category, rather than each
category separately insuring the entire balance. This calculation does not
establish that an allocation is reasonable.
[12 CFR 614.4930 and 614.4932](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part614.html)
and the [FCA interagency questions and answers, Other Security Interests 7](https://www.fca.gov/bank-oversight/guidance-faqs/flood-insurance)
are the legal and guidance basis. Exemptions, private-policy acceptance,
contents and building valuation, deductibles, liens, actual coverage, and
regulatory compliance are not determined here.

The actual scoped synthetic LOS contents witness transfers building coverage
of $250,000, contents coverage of $50,000 or $60,000 and a separate $80,000
contents maximum. It does not transfer loan balance, building maximum, NFIP
availability, policy type or in-force status. The diagnostic therefore holds
that partial wire; it must not fill those fields from the booked fixture or
from absence. Missing contents is not a negative fact. The test's complete FCA
example is a standalone synthetic native case, not a joined LOS review. No
portfolio or live provider is called.

The existing legacy FZD evaluator separately treats missing insurance type as
a negative finding. Its behavior and associated protected test remain
unchanged; the diagnostic does not turn that legacy result into a proven
absence of insurance.
