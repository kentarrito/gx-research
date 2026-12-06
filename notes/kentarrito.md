# kentarrito — gx-research work log

> **Frozen since 2026-12-06.** New prompts and chat summaries go to the kyotoai/notes repo:
> `~/notes/kentarrito/kentarrito.md` (history) and `~/notes/kentarrito/chats/` (one file per chat). GX findings stay in `notes/agents/`.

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

- [x] Add feasibility reviews of 10 GX research ideas (notes/research_ideas/)
    * one md per idea + README summary table (cost in A100-h/USD, task clarity, LLM-gradability, novelty); cost basis = GX paper tables + our 3090 runs
    * recommended order 03 (low-shear BCs) -> 10 (budgeted MF-BO) -> 01 (NT x shear); 08 needs CGYRO, 09 needs Gkeyll (not GX); 04/06 mostly answered in literature
'''
"""
Worked for 1m 28s

あります。今回の目的なら、GKVのGPU移植から始めるより、GPU向けに設計された「GX」を中心に使うのが現実的です。 衝突・不純物・電磁効果を詳しく扱う課題にはCGYRO、壁に接続するプラズマやシース境界にはGkeyllが候補になります。

「スパコンを使わない」は、ここでは手元またはクラウドの単一GPU〜1台のサーバー内の少数GPUで実行するという意味で整理します。GPU対応でも、大規模な設定には多数のGPUが必要になるため、前の10件は一部縮小・置換します。

GPU対応コードの候補

コード	GPU対応・公開状況	向いている研究	今回の位置づけ

GX	NVIDIA向けCUDA/C++。オープンソース。単一・複数GPU対応	局所乱流、トカマク・ステラレータ、磁場配位探索	第一候補
CGYRO	公開コード。NVIDIA・AMD向けGPU実装の報告あり	運動論的電子、衝突、不純物、電磁乱流	詳細な物理検証に使用
Gkeyll	公開コード。CUDAによる単一GPU、NCCLによる複数GPU対応	full-f、開いた磁力線、SOL・シース境界	境界条件の研究に使用
ORB5	GPU対応。利用・入手条件は別途確認が必要	大域的な電磁乱流、高速粒子	今回の小規模実験の主軸にはしない
XGC	GPU対応。大規模HPC向け	セパラトリクス、周辺部、壁を含む大域計算	将来の大規模検証候補


GPU対応については、GXの公式文書、CGYROの性能文書、Gkeyllのインストール文書、ORB5・XGCの公式説明で確認できます。

GKVについては、GPU化の研究報告はあります。 ただし、確認できたOpenACCの報告は、GKVから主要処理を抽出した**「GKVベンチマーク」**を対象にしています。通常の研究計算にそのまま使える、保守された公開GPU版GKVは、今回確認した公開資料では見つかりませんでした。「GPU版が存在しない」とまでは断定できません。

GXには、W7-Xの断熱電子を用いた非線形ベンチマークで、低い速度空間解像度のケースを単一GPUで28分、より高い解像度のケースを4 GPUで90分で計算した報告があります。ただし、これは特定ケースの実測値です。運動論的電子や高解像度計算まで同じ時間で終わるわけではありません。

また、GXとGKVは物理モデルが完全に同じではありません。 特にGXの2024年論文で使われた衝突演算子はDoughertyモデルで、TEMの精度・収束にも注意点が示されています。GKVの多粒子種衝突計算を、そのままGXで代替したとは扱わない設計にします。

以下が、GPU利用を前提に更新した10件です。改善率などは今回提案する判定基準で、論文掲載の保証条件ではありません。 新規性は、最終的に選ぶ平衡・パラメータ領域で再確認する必要があります。


---

1．負の三角度による輸送低減が、電子モデルを変えても維持されるか

使用コード： GX。重要ケースはCGYROで照合。
前案からの変更： 広い多変数走査を、三角度と磁気シアの2変数に絞る。

指令文：

> GXの局所Miller平衡を用い、三角度と磁気シアを変化させてITG乱流の熱流束を求めよ。まず断熱電子で探索し、改善領域・反転領域・境界付近の代表点を運動論的電子で再計算せよ。形状の半径方向微分など、比較する平衡条件を明記し、電子モデルによって配位の優劣が変わる原因を調べよ。



達成条件文：

> 負の三角度で熱流束が20％以上低下する領域、または電子モデルの変更で改善が消失・反転する領域を、収束した非線形計算で示せれば達成とする。独立した検証点でも使える適用条件と、その物理的説明を提示すること。



負の三角度自体の有効性は既知なので、論文の主題は電子モデルに対する頑健性と適用限界です。


---

2．少ない計算回数で、複数条件に強いステラレータ平衡を作る

使用コード： GX＋VMECまたはDESC。
前案からの変更： 大規模最適化を、少数の形状変数による局所探索へ縮小。

指令文：

> 公開されたステラレータ平衡を基準とし、2〜4個の境界形状係数を変えて新たな平衡候補を生成せよ。GXの断熱電子計算で候補を探索し、単一磁力線の最小熱流束ではなく、複数磁力線・複数温度勾配における平均性能と最悪性能を評価せよ。最終候補だけを高解像度化し、可能な範囲で運動論的電子でも確認せよ。



達成条件文：

> 探索に使わなかった磁力線・勾配条件でも、基準平衡より平均イオン熱流束が20％以上低く、事前指定した平衡品質の制約を満たす候補を得れば達成とする。特定の磁力線だけを改善した結果は達成に含めない。



非線形乱流を直接使う最適化は既存研究があるため、限られた予算での頑健な設計を新規性の中心にします。


---

3．低磁気シアで、安く正確に計算できる境界条件を選ぶ

使用コード： GX。
前案からの変更： 最初から境界条件を新規実装せず、既存機能の適用範囲を調べる。

指令文：

> 低磁気シアのステラレータ平衡について、GXに実装された一般化twist-and-shift、exact periodic、continuous drifts等を比較せよ。境界条件ごとに平行領域長と垂直領域幅の収束を確認し、十分長い領域での参照値に対する熱流束誤差、乱流相関、GPU時間を評価せよ。結果から自動的な境界条件選択則を作成せよ。



達成条件文：

> 未使用の検証ケースで熱流束誤差10％以内を保ちながら、固定した標準設定より総GPU時間を半分以下にできれば達成とする。改善が境界での人工的な乱流抑制によるものでないことを示すこと。



これらの境界条件はGXの入力文書に記載されています。**導入済みの手法そのものを新規成果とはしません。**


---

4．D–T混合燃料を、平均質量の単一イオンで近似できるか

使用コード： GX。衝突効果の詳細検証にはCGYRO。
前案からの変更： まず静電・ITG優勢領域に限定する。

指令文：

> DとTを別粒子種として扱い、T混合率を変えた静電ITG乱流計算を行え。初期探索では断熱電子を用い、純D・純Tからの補間、平均質量の単一イオン近似、D–Tの2イオン計算を比較せよ。物理的な密度・温度・磁場・勾配をそろえ、代表ケースを運動論的電子で検証せよ。



達成条件文：

> 平均質量近似からの系統的な偏差を数値・統計誤差を超えて示し、偏差の大きさと発生条件を予測できれば達成とする。偏差が小さい場合は、近似誤差10％以内となる範囲を独立した検証点で確立すること。



質量によって変わる正規化だけで、見かけの同位体効果を作らないことが重要です。前案のTEM・衝突を含む広い探索より軽くしています。


---

5．不純物による乱流抑制を、希釈効果と動的応答に分ける

使用コード： CGYROを主に使用。
前案からの変更： LHDの大域的な蓄積問題から、局所トカマクの有限濃度効果へ変更。

指令文：

> 主イオン・電子・ホウ素不純物を含む局所計算を構築し、不純物濃度と温度勾配を走査せよ。有限濃度の不純物を動的に扱う計算と、主イオンの希釈効果を切り分ける対照計算を比較せよ。代表点では不純物密度勾配を変え、不純物流束がゼロになる勾配を求めよ。



達成条件文：

> 熱流束低減のうち希釈だけでは説明できない成分を定量化し、熱輸送低減と不純物の内向き輸送傾向の関係を示せれば達成とする。希薄不純物近似が有効な濃度範囲と破綻する範囲も示すこと。



CGYROには粒子種別の質量・電荷・勾配と衝突モデルの設定があります。新古典輸送を加えない場合、結論は乱流による輸送傾向に限定します。


---

6．少量の高速イオンで、乱流抑制が最も強くなる条件を探す

使用コード： GXまたはCGYRO。
前案からの変更： 高β・大域的高速粒子不安定性を外し、低βの局所効果に絞る。

指令文：

> 等方Maxwell分布の高温少数イオンを追加し、高速イオン温度と温度勾配を中心に走査せよ。静電または低β条件で、動的な高速イオン応答を含む結果と希釈効果の対照計算を比較せよ。熱イオン・電子・高速イオンの熱流束を分け、線形成長率と非線形輸送の関係を調べよ。



達成条件文：

> 希釈だけでは説明できない熱流束低減領域を確認し、その最適温度が勾配条件に応じてどう変わるかを予測できれば達成とする。代表点では速度空間のエネルギー交換診断などにより機構を裏付け、高速イオン自身の損失も報告すること。



高速イオンによる抑制自体は既知です。限定した形状・運転条件での予測則を目標にし、ICRF分布全体や実機の高速粒子閉じ込めまで再現したとは扱いません。


---

7．磁場圧縮揺動を省略してよいβの範囲を特定する

使用コード： GXまたはCGYRO。
前案からの変更： STEP全体の輸送急増境界から、電磁モデルの近似誤差へ縮小。

指令文：

> 同一の局所平衡について、静電モデル、φとA∥を含むモデル、さらにδB∥を含むモデルを比較せよ。まずβと磁気シアに対する線形走査を行い、モデル間の差が大きい条件と小さい条件を選んで非線形計算せよ。揺動モデルの比較と、βに応じて平衡も変更する比較を区別して実施せよ。



達成条件文：

> δB∥の省略によって熱流束誤差が20％を超える条件、または10％以内に収まる条件を独立ケースで予測できれば達成とする。線形成長率の差だけでは非線形輸送誤差を説明できない場合、その原因を示すこと。



GXにはA∥・δB∥の制御、CGYROには対応する場の設定があります。高βでの省略誤差を調べることで、広範囲の高価な計算を減らす課題です。


---

8．衝突モデルの簡略化が、配位の優劣を誤判定するか

使用コード： CGYRO。
前案からの変更： 衝突演算子の新規実装を避け、既存モデルの比較に集中。

指令文：

> 2つ以上の局所平衡形状を対象に、CGYROの高精度衝突モデルと簡略モデルを比較せよ。衝突度と臨界勾配付近を重点的に走査し、線形成長率、定常熱流束、ゾーナルフローを評価せよ。モデル比較では対応する物理的衝突率をそろえ、形状の性能順位が変化する条件を調べよ。



達成条件文：

> 簡略衝突モデルによる平衡形状の順位逆転、または非線形臨界勾配の10％以上の差を再現可能に示し、その機構を説明できれば達成とする。差が小さい場合は、簡略モデルで順位を正しく保てる範囲を検証すること。



CGYROにはSugamaモデルを含む衝突モデル選択機能があります。衝突モデルの違いが輸送を変えるという既知の結果から、設計判断への影響へ進める課題です。


---

9．開いた磁力線で、境界モデルが壁への熱流束予測をどれだけ変えるか

使用コード： Gkeyll。
前案からの変更： 実質量比の電子・イオンスケール同時計算を、この境界研究に置換。

指令文：

> Gkeyllの公開シース形成ケースを再現し、まず磁力線方向1次元・速度空間2次元の計算で、粒子・熱源、接続長、衝突度を走査せよ。実装済みの運動論的シース境界と、そこから得られる熱伝達を近似する流体的な境界閉包を比較せよ。必要な代表点のみ、空間次元を増やして検証せよ。



達成条件文：

> 簡略境界閉包が壁への熱流束を20％以上誤る領域を特定し、補正式または適用条件を未使用の検証ケースで確認できれば達成とする。粒子・エネルギー収支の閉合を示し、低次元計算だけの場合は3次元乱流の結果として主張しないこと。



Gkeyllには低次元から5次元位相空間までのジャイロ運動論モデルと、シース形成の公開例があります。低次元でも明確な物理課題を設定できる点が利点です。


---

10．GPU予算を固定して、通常の探索より効率よく低輸送条件を発見する

使用コード： GX＋Pythonによる探索制御。
前案からの変更： 大規模学習モデルを作らず、少数データの能動学習にする。

指令文：

> 三角度、磁気シア、温度勾配などから2〜4変数を選び、GX計算を自動実行する探索系を構築せよ。ランダム探索、通常のベイズ最適化、低解像度と高解像度を使い分ける多忠実度探索を比較せよ。全手法で同じ物理制約と総GPU時間予算を使い、最終候補を高解像度で再検証せよ。



達成条件文：

> 複数の独立探索において、同じ性能目標までの総GPU時間を通常のベイズ最適化の半分以下にするか、同一予算で有意に優れた候補を安定して発見できれば達成とする。失敗ジョブ、学習、追加検証の費用を含め、粗い計算への過適合を除外すること。



代理モデルやAIエージェントによる最適化には既存研究があります。今回は小さいGPU予算での再現可能な探索効率を主題にします。


---

実行環境が未指定なので、次は実測前の計画上の目安です。VRAMだけでは実行時間を判断できず、GPUの演算性能、精度、解像度にも左右されます。

環境	最初に狙う範囲

単一NVIDIA GPU・24〜48GB級	GXの断熱電子、線形走査、限定した非線形ケース。①③④⑩を優先
大容量GPU 1枚〜同一サーバー内の少数GPU	運動論的電子、複数粒子種、電磁効果の代表ケース。⑤〜⑧へ拡張
多数GPUを必要とする設定	今回は対象外。実質量比の広帯域マルチスケール乱流や実機全体の大域計算は別計画


複数GPUでは通信速度も効き、GXの並列分割にも制約があります。手元のGPUを増やせば単純に比例して速くなるわけではありません。

まずはGXで③境界条件、①負の三角度、⑩予算制約付き探索の順に着手するのがよいと思います。 最初のベンチマークでピークVRAM・定常状態までのGPU時間・収束に必要な解像度を測れば、残りの課題を実際の予算に合わせて選べます。
"""

Here are 10 new research ideas using gx. Please investigate each idea on the internet and write md file for each idea (gx-research/notes/research_ideas/). You should check how much time and cost it takes to do each research, if the task and goal is clear, if llm can evaluate if the research is successful or not clearly, and if its a open question or not.
'''

- [x] Add agentloop (planner/reviewer/simulator/analyst/auditor on GX, 5 USD/day cap) and run 2 real loops; design note notes/agent_structure.md
    * follow-up (build + 2 loops): open; issues/questions sent to the user before coding (reranker pod cost, agent code exec on shared EC2, research goal, day boundary, GPU limit)
    * built `agentloop/` (orchestrator, ledger + 5 USD/JST-day cap, Vast GX + reranker pods, verifier + build check, notes in notes/agents/<role>/, per-agent tracking, cron watchdog); design + caveats in notes/agent_structure.md §8
    * offline test (fake GPU, 1 loop) passed, 0.074 USD
    * first real 2-loop day (2026-12-02, 0.21 USD, 16 min): both loops FAILED for infrastructure reasons, no GX run happened: (1) GX build died in apt (held libnccl*, rc=100) -> fixed in setup_gx_vast.sh; (2) loop 2 re-ran the same plan on the same dead GPU -> GX is now provisioned at day start, retried once on a fresh host, and a provisioning failure stops the day; (3) reranker boot ssh hung (the `&&` chain was backgrounded as a whole) -> fixed in vast.py
    * agent-written infra notes (5) deleted: they described the now-fixed bug; kept the planner/reviewer notes (W7-X input facts checked against the GX source)
    * next: `--check` infra test (GX build + Cyclone build check + reranker, no agents), then rerun the 2 loops; task stays open until real GX results exist
    * check 2 (fresh host): build check PASSED, gamma_max 0.14312 at ky 0.400 (matches 12-01); the check-1 NCCL failure was host-specific -> provisioning now smoke-starts GX (40 s) and blacklists bad hosts; gotchas 9-10 in notes/agents/03
    * 2nd real 2-loop day (2026-12-02, 87 min, 1.15 USD counted / ~1.7 USD real): E20261202-03 'supported' (W7-X linear, 4 parallel BCs agree: exact periodic <=5 %, continuous drifts 0.8 %, fix aspect 0.5 %), E20261202-04 'inconclusive'; numbers reproduced from stored verifier output
    * review found what the agents missed: the npol scan held ntheta fixed (length x resolution confounded), nkx=1 linear runs have no kx coupling; wrote gotchas 11-14, corrected two agent notes, added reviewer confounder check; booz_xform added to the GX setup; note tau 3.0 -> 5.0 (notes were served at every point)
    * details: notes/agent_structure.md §8.1, notes/agents/02_experiment_log.md (E4/E5)
    * check 1 (0.33 USD, 33 min): apt fix works, GX builds, reranker boots and answers (boot took ~33 min); Cyclone build check FAILED: GX dies in 2 s at `ncclCommInitRank` (src/grids.cu:174). Suspect: unholding libnccl let apt pull a newer NCCL than the CUDA 12.4 image expects (12-01 had 2.21.5); check 2 collects dpkg/ldd/driver facts + tries NCCL env flags and a 2.21.5 pin (`--check --no-reranker`)
    * literature: AI Scientist v2, co-scientist, DeepScientist, Kosmos, Foam-Agent, Plasma GraphRAG, Luo et al. pitfalls
    * main suggestions: novelty check before GPU runs, pre-registered success rules, deterministic verifier, findings store; notes for both agents now, rmtrain only for the sim agent (task-suite reward + GX result cache), not for the planner (too few episodes, judge-trained r0 lesson); budget reservation + instance-hour billing + no-progress stop
'''
From the recent papers about automatic scientific research by llm agent, what agent structure would be good to do plasma simulation? In my plan, 

planning agent -> simulation agent -> result check agent (search paper on the internet, check feasibility and novelty)

Also I'm thinking if I could integrate knowledge notes + rmtrain system I did in seimei exp33 into the simulation agent and the planning agent. (reward for simulation: made from errors, reward for planning: made by result check agent)

Also I will make a cost checker to check how much seimei agents (default: glm-flash) spend the token and how much gpu server for gx costs. I will set cost limit in a day, and let seimei agents run until it exceeds the daily limit. 

What do you think about my ideas? Suggest yours. Also write the idea into the notes/agent_structure.md
'''

'''
Follwing the feedbacks below, create the code you'd add and run 2 loops with it.

* Let's integrate your four changes. But for memory, each agent should be able to write notes inside notes/agents/. To avoid notes/agents/ become messy, ask each agent to write their notes inside notes/agents/<agent type>/<number>_**.md. 
* Let's first go with the base rmsearch (qwen reranker).
* I wanna track and evaluate each seimei agent so you should save important parameters regarding it (when it starts and end, how much it took, how many input and output tokens, etc.)
* Daily cap: $5
* Now use glm flash for all the agents (I will gradually scale up the model later)
* Yes agents can flexibly create vast instances. But please make sure to include vast instance cost into the limit as well, and make system stops the vast if agents use too many gpus. Also make sure to end the used vast instance once the experiment of the day finishes.
* EC2 is better because it takes time to set up SEIMEI too.


If you still have questions or you find any potential issues, tell me before you create the code
'''

'''
A. Separate pod. Please calculate the rmsearch cost with $0.1 / M tokens instead of the gpu time.
B. Go with your suggestion
C. Japan date
D. No you dont need to ask for my ok
'''

'''
2 loops, 0.21 USD of 5; 2 loops finished; instances destroyed

ok after 16 min. Log: .agentloop/2026-12-02/day.log

I got these 2 pushes
'''

'''
ok after 33 min. Log: .agentloop/2026-12-02/check.log

Go next
'''

'''
ok after 13 min. Log: .agentloop/2026-12-02/check2.log

Go next
'''

'''
2 loops, 1.15 USD of 5; 2 loops finished; instances destroyed

ok after 87 min. Log: .agentloop/2026-12-02/day.log

I got this
'''

## Dec 3

- [ ] Daily agent loop at 06:00 JST (cron, up to 8 loops / 5 USD) with ntfy pushes at start and per loop outcome; Dec 2 summary
    * `scripts/cron_agent_day.sh` (cron `0 21 * * *` UTC = 06:00 JST; was 18:00 JST in the first version); outcome labels SUCCESS / RESULT / NO CLEAR RESULT / NO RUN / FAILED; auditor re-asked once if it gives no verdict
    * tested with 2 fake-GPU loops (0.15 USD, pushes ok); first cron firing 2026-12-04 06:00 JST; details notes/agent_structure.md §8.2
    * follow-up: moved to 06:00 JST; today's full day (max 8 loops) started by hand at 12:45 JST; open until that day ends
    * Dec 2 summary given in chat; Cyclone spectrum vs GX reference (<= 3e-4 except ky 0.05) added to notes/agents/02_experiment_log.md
'''
This session is named kentarrito plasma 2. I wanna set daily seimei expeiriment automatically start jst 6pm everyday. You should send ntfy when it starts and when every loop finishes. In the ntfy message, I would like to know success or fail or didnt get meaningful result from simulation or something like that. 

Also I want you to summarize the expeirments yesterday. Im also curious about cyclone bench especially.
'''

'''
Oh no please modify it to jst 6am in the morning. Also you can start the full run today from now. You should start one for each day at 6am from tmrw. Today is special because it has passed 6am already
'''

## Dec 4

- [x] Explain how the daily GX experiments are going, with background and technical terms explained
    * answered in chat (Dec 2-4 agent-loop results: W7-X low-shear BC/length convergence, Miller low-shear cross-check); no files changed besides this log
'''
How are the daily gx experiments going? Is it succeessful??

Explain what the AI found so far in detail. Since I dont know so much about this field, I want you to explain technical terms in detail. Give me background info too.
'''

- [x] Rename SEIMEI_ to SEIMEI_plasma, clone SEIMEI_rmtrain (kentarrito/main), repoint paths
    * gx-research paths (agentloop/config.py, scripts/*agent_day.sh, notes) and ~/AGENTS.md now use ~/SEIMEI_plasma; ~/.venv-gxagent editable install repointed
    * temporary symlink ~/SEIMEI_ -> SEIMEI_plasma kept so the Dec 4 orchestrator (started with the old path) keeps working; remove after it ends
'''
Wanna create a different directory for rmtrain experiment. Rename the current one to SEIMEI_plasma, and git clone one to SEIMEI_rmtrain. In the new repo, switch the branch to kentarrito/main. Also change agent md so accordingly
'''

## Dec 5

- [x] agentloop: BC problem to nonlinear, 4+4 loops with idea 01 (half cap each), feedback store, planner search, GX code edits, reranker retry
    * user choices (asked first): half budget each (2.5 USD) with order BC then NT; GPU limits 90 min/job, 120 min/loop; planner gets web+literature search; GX edit tool on the GPU instance only; failed reranker pod destroyed + 1 retry
    * tool check: web_search / literature_search / write_note work (live test); planner had no search and no role had edit before (edit was off by design: it would write on the shared EC2)
    * feedback: notes/agents/feedback/ (README = format), injected into every agent's context; pointer note notes/agents/05_feedback.md + ~/AGENTS.md; F001 = your nonlinear decision
    * tested offline (stub day, FakeGX tools, 1 real-GLM loop per problem, 0.21 USD); gx_patch not yet run on a real instance; details notes/agent_structure.md §8.3
'''
1. Yeah lets point to the planner about non-linear thingy. I wanna also add this feedback system. Prepare some place for user or some agent to put feedback to some runs or outcomes, and let any gx agent to be able to refer to the feedback. Feedback should be organised somewhere in the agent note directory. Also you should add knowledge siting the feedback file so that agent can refer to it from next time. 

Also from tmrw, I wanna spend 4 loop for the current problem and 4 loop for a new problem (lets go with the first research idea). 

Also please check if websearch and edit tool are working properly. Websesrch let planner check info on the web and edit let it modify gx code and write note. Please check this point.

Regarding my instruction, if you have another suggestion, ask me before you modify it.
'''

- [x] Extra SSH key for logging in to the EC2 (no root needed)
    * answered in chat: generate the key pair on your own PC or Android phone (Termux / Termius / ConnectBot)
    * phone public key appended to ~/.ssh/authorized_keys (comment kentarrito-phone, SHA256:ti+h7jj4...); old key kept; backup ~/.ssh/authorized_keys.bak.20261204
'''
Is it possible for you to make different ssh key for logining in to this instance? If you need root, give me commands to run in root
'''

'''
Is there any way to do it on my android phone?
'''

'''
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIMmGG9fLL+qCcXo0FuUX3IQw6xo+DKcgI8cF5msPW8a3

Heres the new public key
'''

- [x] Can Claude refer to artifacts?
    * answered in chat: yes, via the Artifact tool (list / read by claude.ai/artifact URL); listed the 4 visible artifacts
'''
can you refer to artifact?
'''

- [x] Initial notes repo: README, shared guides, agent templates, kentarrito folder
    * built at ~/notes (local main, 1 commit, remote https://github.com/kyotoai/notes.git); details in ~/notes/kentarrito/chats/20261205-000.md
    * user created kyotoai/notes; accepted kentarrito's write invitation via API, pushed main
'''
please create git clone kyotoai/notes repo in here and create the code inside like

notes/
  shared/
    1_how_to_setup_aws.md  # something human will read. should be plain and simple to read using plain english
    ...
    README.md
  agent_templates/
    AGENTS.md
    CLAUDE.md
  kentarrito/  # collaborator name
    agents/
      1_***.md # detailed info like ones in ai_notes
      ...
      README.md
    chats/ # where prompt and summary of output are here. one md corresponds to one chat
      20261205-000.md  # create md instead of directly putting into
      ...
    kentarrito.md  # history of modification (the prompt currently here
    ...   # free space. each collaborator can use this freely
  README.md    # Basic info about how to start working and how this repo works.

About this notes:

* Each collaborator should update this every time they make new modification on their branch
* Only use main. Just merge local main directly to origin/main
* Be careful when modifying shared, agent_templates and README.md in root.


Please see SEIMEI_/notes and create the repo and push it
'''

'''
I already created the repo
'''

- [x] Open-source CAM systems and whether they fit the web service (blueprint quote)
    * answered in chat (web search): FreeCAD CAM (LGPL, headless Python) / ocp-freecad-cam, OpenCAMLib (LGPL), PyCAM/CAMotics (GPL), Kiri:Moto (MIT)
    * no ~/web-service dir here; assumed seimei_deploy + SEIMEI_/seimei/blueprint (2D drawing -> rule-based minutes -> JPY). Not GX work; no code changed
'''
Is there opensource cam system? Do you think its integratable in the webservice? Search on the web
'''

- [x] Debug 12-05 provisioning failure; daily Claude review as a scheduled session on the EC2 (phone-visible), feedback via md
    * 12-05 day ran 0 experiments: both GX instances + 2nd reranker 'not ready after 900s', 1st reranker smoke curl empty (JSONDecodeError); 0.21 USD GPU
    * fixed in agentloop/vast.py: no host-key pinning for Vast hosts (suspected cause), timeout 1500 s, not-ready machine blacklisted, error says why; reranker smoke retried 10 min + log tails
    * probe scripts/probe_gx_provision.py launched (detached, push on finish); details notes/agent_structure.md 8.1, gotcha 15
    * probe OK: ready 71 s, built + smoke 11.4 min, destroyed (one host; cause of 12-05 still unproven)
    * daily Claude review (user chose: EC2 cron + claude -p, feedback + notes only, 13:00 JST): scripts/claude_daily_review.sh (+ _prompt.md), cron installed; validation run on 2026-12-04 launched
    * validation review of 12-04 (3 min): 4 verdicts disputed, F002-F004 written, committed; its git push was refused by the headless allowlist
    * follow-up: moved to cloud scheduled task 'GX daily review' (trig_01BsFbWaVZ5pefDUC5E55fB4), 12:46 JST daily, Opus, fresh session in the
      kentarrito-plasma bridge env (EC2, phone-visible); claude -p cron removed, script kept as headless fallback (wrapper now commits)
'''
check today's gx run. I think it didn't go well. please debug it. Also, I wanna scedule claude code run to investigate the gx system and experimental result everyday and try giving the feedback through feedback md file. 

If you think this system (claude and human gives feedback to the seimei system) doesn't work, tell me before)
'''

'''
Hmmm, I wanna run claude code from remote like here. This way, I can check everyday with my phone. Is it possible?
'''

## Dec 6

- [ ] 2026-12-06 empty day: registry fail-fast, GX/reranker on separate machines, smoke diagnostics, 4 GX attempts, book booting pods
    * cause confirmed in day.log: GX + reranker on one machine (138174) with no Docker Hub access (2 x 25 min wasted); 2nd GX smoke
      returned empty stdout (no rc/stderr kept), 2 attempts max -> day stopped, noticed only after the 45-min reranker wait
    * fixed review items 1-4 (mock-tested only; rerun below is the first real test); details notes/agent_structure.md 8.1, gotcha 16
    * rerun of 2026-12-06 with the fixes launched 16:02 JST (detached cron_agent_day.sh 8, same JST-day ledger/cap); result pending
      (pushes from the orchestrator; review it next session / in tomorrow's daily review)
'''
Day empty again (0 loops): GX provisioning failed twice (Docker Hub refused on host, then silent smoke fail). No feedback changes; 4 infra fixes listed for you.

I got this push. Please see the experiment today
'''

'''
run the today's one again with the fix.
'''

- [x] AWS CLI: switch to new IAM user kentaro-agent + shared guide notes/shared/5_how_to_setup_aws_cli.md (kyotoai/notes)
    * verified: sts -> user/kentaro-agent, region ap-northeast-1; now the [default] profile
    * old sekikentaro key removed from ~/.aws only (user's choice); it stays active in AWS (used elsewhere)
    * not GX work; details in ~/notes/kentarrito/chats/20261206-000.md
'''
I created kentaro-agent. I wanna reauthenticate the aws-cli command with the new access key and secret key. 

Also please add a doc to notes/shared/ about how to setup aws-cli
'''

'''
I configured the keys
'''

'''
Please delete the old access key and just use the new one ans set it as a default
'''
