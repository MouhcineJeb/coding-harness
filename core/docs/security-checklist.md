# Security and privacy checklist

For changes touching login, permissions, personal data, webhooks, uploads, payments or LLM prompts.
Answer each line in the spec or the review: yes, no, or not applicable with the reason.

**Access**
- Is every new route refused without login, unless it is on an explicit public list? Is there a test for it?
- Can customer A reach customer B's data by changing an id? Is there a test that tries?
- Do state-changing forms have CSRF protection? Are login attempts limited?

**Input**
- Is every external input validated for type, size and allowed values?
- Do webhooks verify the sender's signature on the raw body, and ignore replays and duplicates?
- Are SQL queries parameterised, and is output escaped, including text written by an LLM?

**Secrets and data**
- Do secrets come only from the environment, and stay out of logs, errors and URLs?
- Which personal data is stored, why, for how long, and how is it deleted? Is anything stored that isn't needed?
- Are logs free of message content, names, phone numbers and emails?
- Which third parties receive personal data? Is that covered by a contract and the privacy notice?

**LLM**
- Can text from a user trigger an action that a human or the code doesn't check?
- Is everything the model outputs treated as untrusted: ids, amounts, links?
- Is there a cost limit per conversation and per customer? Are there prompt-injection cases in the evals?
