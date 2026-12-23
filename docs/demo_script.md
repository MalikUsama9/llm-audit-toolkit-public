# Demo video script (2 to 3 minutes)

Video: https://youtu.be/MqkUVLK0wZI
Live demo: https://llm-audit-toolkit.streamlit.app (fictional data only)

Record at 1080p, add captions, and use a clean browser with no personal tabs.
Adapt the "Say" column to your own words, and use the commands you actually ran.

| Time | Show | Say |
|------|------|-----|
| 0:00-0:15 | Title, then a chatbot giving a wrong answer | "Chatbots look fine until a customer gets a wrong refund policy. Most owners never find out." |
| 0:15-0:35 | Terminal: test set generation (`data/demo/testset.jsonl`) | "I generate over 100 test questions from the company's own documents, plus tricky and adversarial ones." |
| 0:35-1:00 | Terminal: `audit run --target configs/audit.yaml --testset data/demo/testset.jsonl` | "The toolkit tests any chatbot through its API, without touching the client's code." |
| 1:00-1:30 | Dashboard: Overview and Categories | "Here is where the bot fails: numbers, unanswerable questions and prompt injection." |
| 1:30-1:55 | Failure explorer, one bad answer next to the reference | "Each failure shows what the bot said, what is correct, and why it is wrong." |
| 1:55-2:15 | Run comparison (before/after) | "After fixes, 88 of 118 became 95 of 118. The intervals overlap, so I call it a suggestive improvement, not a proven one." |
| 2:15-2:35 | PDF report pages | "The client gets a report with prioritized fixes and the limits stated." |
| 2:35-2:50 | Contact slide | "I offer fixed-price chatbot audits. Link below." |

## Before recording
- [ ] Use the demo database only (fictional Tidewell data), no real keys visible on screen
- [ ] Close personal tabs and notifications
- [ ] Have the sample report open: `examples/sample_report.pdf`

## After uploading
- [ ] Captions on, length between 2 and 3 minutes
- [ ] Description links (repo, live demo, report) work. Check after verification.