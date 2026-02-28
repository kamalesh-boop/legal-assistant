# Example questions for the AI Legal Assistant

The assistant uses context from **legal_docs.json** (Indian Constitution, IPC, Contract Act, CrPC, RTI, etc.) and any **PDFs** in `backend/data/pdfs`. Try these to see answers with sources and confidence.

## General / definitions
- What is an act in law?
- What does contract mean under Indian law?
- Who is a consumer under the law?

## Indian Constitution
- What does Article 21 say about life and liberty?
- What are the rights under Article 19?
- When can I approach the Supreme Court for my rights?

## Indian Penal Code (IPC)
- What is the punishment for murder?
- What is Section 420?
- Define rape under IPC.

## Contract Act
- When is an agreement a contract?
- What makes a consideration lawful?

## Criminal Procedure (CrPC)
- When can police arrest without a warrant?
- How do I get anticipatory bail?

## RTI, Consumer, Companies, etc.
- How do I apply for information under RTI?
- What is a company under the Companies Act?
- When is a cheque bounce an offence?

## If you added PDFs in `data/pdfs`
- Ask about topics covered in your PDFs (e.g. "What does [your document] say about …?").

Restart the backend after adding or changing PDFs so they are re-indexed.
