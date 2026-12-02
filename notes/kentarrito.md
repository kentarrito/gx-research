# kentarrito — gx-research work log

## Dec 1

- [x] Exp34: GX gyrokinetic code on Vast.ai (build + CBC linear, R/LT scan, nonlinear)
    * details in `notes/agents/` (01 setup, 02 experiment log, 03 gotchas, 04 open questions)
'''
I wanna do experiments using gx. 

here's the detail:
https://gx.readthedocs.io/en/latest/Install.html

I wanna set this up using vast.ai instance. please try to run some experiments referring to the html and docs in SEIMEI_.

Also modify AGENTS.md so that everything will be written in notes/kentarrito/plasma.md instead of kentarrito.md
'''

- [x] Move GX results/scripts to gx-research; write findings to notes/agents/; update AGENTS.md
'''
I created gx-research repo now. Please write all of your important results and md files and scripts there. Also I made notes/agents/, where you should write everything you found through running the experiments. Also modify AGENTS.md so that next time ai writes everything in there
'''

- [x] gx-research: push to GitHub
'''
please git push gx-research to https://github.com/kentarrito/gx-research.git
'''

- [x] AGENTS.md rewritten for gx-research (prompt log here, auto-push, no heavy files)
'''
I wanna change AGNETS.md in the root for gx-research instead of SEIMEI_ following

* Delete unnecessary instructions for SEIMEI_
* Write my prompts in gx-research/notes/kentarrito.md
* Push your changes to main automatically after you modify. Don't push heavy files like result files.
'''

## Dec 2

- [x] Why was the SEIMEI_ repo removed?
    * not done by an agent session: old checkout deleted outside Claude, fresh clone of kyotoai/SEIMEI_ at 2026-12-02 00:33 UTC (reflog); reason unknown
    * lost with it: unpushed local commit 49f72e0 (exp34 duplicate of gx-research) and the old plasma.md log entries; gx-research already holds the GX content
'''
I found seimei repo was removed earlier. Do u know the reason? One you can see now is what I installed earlier
'''

- [x] Delete the plasma-related Vast instance
    * destroyed `kentarrito-gx` (RTX 3090) using only VAST_API_KEY from .env.ec2; left `seimei-reranker` (not plasma) running
    * .env.ec2 has no VAST_GX_INSTANCE_ID; `/api/v0/instances/` listing is deprecated (410), use `/api/v1/instances/`; DELETE still works on v0
'''
Delete vast instance you created. Vast config in .env.ec2 is not correct I guess. Just use the key and delete plasma related one
'''

- [x] Delete seimei-reranker Vast instance
    * destroyed 62706236 (RTX A6000); no Vast instances remain on the account
'''
Please delete that one too
'''
