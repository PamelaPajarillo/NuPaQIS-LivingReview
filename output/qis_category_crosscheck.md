# QIS 分類の修正点：クロスチェック用まとめ

## 再検討後の提案（2026-12-15）

現行案は[提案 PDF](pdf/qis_category_reorganization_summary.pdf) と [417 件の判定表](qis_category_proposal.json) にまとめた。以下の第 1〜8 節はクロスチェック時点の判断と件数を記録している。今回の再検討で判断が変わった点を先に示す。

- **主分類。** [2411.13161 の第 7 節](https://arxiv.org/pdf/2411.13161#page=32) では著者が時間発展を応用例と位置づけている。オービフォールド格子による共通の定式化が中心なので、Representations and Encodings を主、具体的な時間発展回路を示した Real-Time Dynamics を副にする。前者は主 43 件・副 1 件、後者は主 89 件・副 8 件。第 2 節のほかの 8 件の判断は維持した。時間発展を解くこと自体が主題であれば、数値結果がなくても Real-Time Dynamics に入る。
- **横断的な総説・白書。** Cross-Topic Overviews は、複数の QIS 大分類にまたがり、主な研究課題を一つに絞れない総説・白書に限る。同じ課題に複数の手法を使う場合や一つのシステムに複数の応用例がある場合は、その中心課題に置く。大分類が一つなら、その中で最も詳しく扱った項目に置く。該当する横断的な文献は 16 本（総説 9 本、白書 7 本）。
- **手法タグ。** `QIS_Methods` は 10 種をアルファベット順に並べる。主たる成果にその手法を使うか、設計・評価する場合に付ける。比較対象としての言及や将来の可能性だけでは付けない。未付与は不使用を保証しない。タグの有無は主分類・副分類やヒートマップに影響しない。
- **解説。** 量子ウォークの原文と総説へのリンクを QIS Methods に置いた。[2502.14374](https://arxiv.org/abs/2502.14374) は量子ウォークと振幅推定を使って断面積を求める。Quantum Sampling 以外にも該当する例である。Simulation of Quantum Systems はテンソルネットワーク等、量子情報理論に基づく古典計算を含む。光子を使う離散変数の計算も含むことを光量子計算の解説に追記した。
- **判定理由。** [1908.04475](https://arxiv.org/abs/1908.04475) はシミュレーテッドアニーリングと D-Wave 2X の両方を用いた。[INSPIRE 2785199](https://inspirehep.net/literature/2785199) の課題は合成データでの崩壊木の再構成である。両者の説明を修正した。NuPa 側の分類は変更していない。

### 横断的な概説と個別分野の総説の境界

以下の 4 本は主分類を変更し、論文種別は Review のままにした。

| 論文 | 主分類 | 判断の根拠 |
|---|---|---|
| [2508.03126](https://arxiv.org/html/2508.03126v2) | Equilibrium Properties and Spectra | 第 3・4 節で比較する手法はいずれもハドロン質量スペクトルを求める。 |
| [2401.16208](https://arxiv.org/pdf/2401.16208) | Search and Combinatorial Optimization | ジェットの分割、ループ図の因果的配置の探索、数値積分は同じ大分類に収まり、前二者が中心。 |
| [2011.11478](https://arxiv.org/pdf/2011.11478#page=6) | Search and Combinatorial Optimization | 飛跡再構成をエネルギー最小化問題として記述し、QUBO に変換する。 |
| [2408.11741](https://arxiv.org/pdf/2408.11741#page=4) | Simulator and System Design | 量子・古典計算を統合するシステムとワークフローが主題で、HEP は応用例。 |

[2511.16713](https://arxiv.org/pdf/2511.16713) は、事象ごとの飛跡・ジェットの割当てと、ニューラルネットワークやカーネルを使った判別則の学習の両方を扱うため、横断的な総説に残した。

### 旧主分類と手法タグの照合（内部確認用）

旧主分類から提案後の主分類への移動表では、対象 413 本を 1 本 1 回ずつ数える。ここでは同じ 413 本を手法で再集計した。タグが付くのは 240 本（1 種 208 本、2 種 29 本、3 種 3 本）、延べ 275 件。別途確認した境界事例 4 本にタグはない。計算関連を主分類とする 404 本に限ると、タグあり 236 本、なし 168 本。

以下では旧主分類の各項目に対応するタグを一つ以上持つ論文を、INSPIRE ID ごとに数えた。「旧主から」「旧副から」「その他から」の合計が右端になる。「対象外」は旧主分類のうち、その行に対応するタグが付かなかった論文で、別のタグが付くこともある。

| 旧項目 | 旧主の総数 | 対象外 | 旧主から | 旧副から | その他から | タグ付き論文 |
|---|---:|---:|---:|---:|---:|---:|
| Amplitude amplification and estimation | 10 | 3 | 7 | 0 | 2 | 9 |
| Error mitigation and noise robustness | 9 | 0 | 9 | 2 | 22 | 33 |
| Quantum walks | 2 | 0 | 2 | 0 | 2 | 4 |
| Quantum annealing | 29 | 5 | 24 | 4 | 3 | 31 |
| Continuous variables and photonics | 9 | 0 | 9 | 2 | 0 | 11 |
| Analog quantum simulators | 42 | 22 | 20 | 4 | 5 | 29 |
| Tensor network methods | 41 | 5 | 36 | 4 | 15 | 55 |
| Variational quantum algorithms | 64 | 8 | 56 | 15 | 31 | 102 |

振幅に関する旧項目は Amplitude Amplification 6 本と Amplitude Estimation 4 本に対応し、[2401.16208](https://arxiv.org/pdf/2401.16208) が重なるため実数は 9 本。誤りに関する旧項目との比較には Noise Mitigation 28 本と Quantum Error Correction 5 本を用いた。旧分類の名称とタグの適用範囲は完全には一致しない。

例えば [1605.04570](https://arxiv.org/abs/1605.04570) は旧主分類が Analog quantum simulators だが、イオントラップでデジタル時間発展を実行しているため、アナログのタグは付けていない。逆に [2207.10694](https://arxiv.org/abs/2207.10694) は旧主分類が時間発展で、シャワー生成に量子ウォークを使うため Quantum Walks が付く。

### タグ付与の判断例

| 手法タグ | 件数 | 判定の例 |
|---|---:|---|
| Quantum Walks | 4 | シャワー等の標本生成 3 本と断面積の推定 1 本。 |
| Amplitude Amplification | 6 | [2204.06496](https://arxiv.org/pdf/2204.06496#page=7) と [2209.08914](https://arxiv.org/pdf/2209.08914#page=3) の振幅符号化と反復測定は増幅に含めない。 |
| Amplitude Estimation | 4 | 確率に符号化した量を推定する。内部操作だけを理由に振幅増幅を併記しない。 |
| Noise Mitigation | 28 | 測定誤差の補正、ゼロノイズ外挿、対称性を使った事後選択など。ノイズ下での性能評価だけでは付けない。 |
| Quantum Error Correction | 5 | [2301.10207](https://arxiv.org/pdf/2301.10207#page=3) の部分的な誤り訂正と [2402.16780](https://arxiv.org/abs/2402.16780) のガウス則を利用した誤り訂正を含む。 |

提案 PDF はリポジトリのルートで `python3 output/make_qis_summary.py` を実行して再生成できる。判定表と `NUPAQIS_METHODS.yaml` を読み、判定表をそのまま PDF に添付する。依存パッケージとフォントはスクリプト冒頭を参照。

---

## クロスチェック時点の記録（以下、第 1〜8 節）

2026-12-15 作成。以下の比較は、分類再編案 `0e9cd09` に対してクロスチェックで加えた変更 `377d341` を対象とする。分類とは別に、INSPIRE で統合された論文の ID を 2938333 から 3201422 に直した（Λ の電気双極子モーメントの論文）。

再編案は、論文の主分類を技法ではなく研究の目的で決め、計算の方式は `QIS_Methods` のタグに分ける。この方針は合理的と判断した。ここにまとめたのは、その案に残っていた不統一と抜けへの修正である。NuPa 分類は変えていない。

## 1. 特に確認してほしい点

次の 5 点は、要旨だけでは一意に決まらず、判断が分かれうる。

1. **2411.13161 の主分類。** Real-Time Dynamics を主、Representations and Encodings を副とした。オービフォールド格子による定式化を主な成果とみるなら、逆になる。同じ定式化を扱う 2011.06576 と 2401.12045 は Representations and Encodings にある。
2. **グループ名 Simulation of Quantum Systems。** 旧名は Quantum Simulation だった。テンソルネットワークによる古典計算も含むために変えた。ほかに良い名前があれば、論文の配置は変えずに置き換えられる。
3. **タグを 5 つに限ること。** タグは「どの方式で計算するか」だけを表し、個々の技法は記録しない。ノイズ低減やカーネル法で論文を横断的に探す需要が大きいなら、その分だけ増やす余地がある（4 節）。
4. **Continuous-Variable and Photonic Computing を 1 つのタグにすること。** 11 件と最も少ない。ほとんどは連続変数を使うが、INSPIRE 2114953（光子の周波数モード）と 1712.02054（偏光もつれ光子）は光を使うだけで、連続変数の計算ではない。量子ビットの回路とは別の計算方式として、まとめて残した。
5. **副分類を付けた 5 件。** 「独立した成果がある場合だけ」という規則に照らし、2411.13161、2212.14030、2301.10787、2402.06607、2109.12636 の副分類が妥当かを見てほしい。

## 2. 主分類を変えた論文（9 件）

「＋」の後は副分類である。

| 論文 | 変更前 | 変更後 | 根拠 |
|---|---|---|---|
| [2411.13161](https://arxiv.org/abs/2411.13161)<br>A universal framework for the quantum simulation of Yang-Mills theory | Quantum Circuits and Subroutines | Real-Time Dynamics<br>＋Representations and Encodings | SU(N) ヤン・ミルズ理論の時間発展を、明示的な回路まで与えている。理論に依存しない形を与えるオービフォールド格子による定式化は、別の成果とみて副分類にした。arXiv 版の要旨は、時間発展を定式化の「応用例」と呼んでいる。 |
| [2506.18966](https://arxiv.org/abs/2506.18966)<br>Universal framework with exponential speedup for the quantum … | Quantum Circuits and Subroutines | Real-Time Dynamics | QCD を含む理論について、トロッター分解 1 ステップの回路とコストを与えている。 |
| [2212.14030](https://arxiv.org/abs/2212.14030)<br>General quantum algorithms for Hamiltonian simulation with … | Benchmarking and Resource Estimation | Real-Time Dynamics<br>＋Benchmarking and Resource Estimation | 時間発展のアルゴリズムを導入する論文で、要旨の主語もアルゴリズムである。定式化と計算モデルごとの資源比較は副分類にした。 |
| [2301.10787](https://arxiv.org/abs/2301.10787)<br>Unravelling physics beyond the standard model with classical and … | Classification and Regression | Representation Learning and Anomaly Detection<br>＋Classification and Regression | 要旨は課題を異常検知と位置づけ、人工的に作った異常で学習した分類器で新物理事象を探す。量子による分類精度の改善は、要旨で別の検討として書かれている。 |
| [2110.06098](https://arxiv.org/abs/2110.06098)<br>Variational approaches to constructing the many-body nuclear ground … | Equilibrium Properties and Spectra | State Preparation Protocols | 要旨に、核の基底状態を近似的に構成し「後に動力学計算で使う」とある。 |
| [2402.06607](https://arxiv.org/abs/2402.06607)<br>Real-time Dynamics of the Schwinger Model as an Open Quantum System … | Open Quantum Systems and Decoherence | Real-Time Dynamics<br>＋Open Quantum Systems and Decoherence | 媒質中の弦の時間発展を追う。類似の 2010.03571 と 2608.31173 は Real-Time Dynamics にある。定常状態の構成は、開放系としての別の結果とみた。 |
| [2109.12636](https://arxiv.org/abs/2109.12636)<br>Hybrid Quantum Classical Graph Neural Networks for Particle Track … | Benchmarking and Resource Estimation | Classification and Regression<br>＋Benchmarking and Resource Estimation | トラック再構成用のハイブリッドグラフネットワークを学習させる。ほぼ同じ設定の 2012.01379 は Classification and Regression にある。回路の表現力の比較は副分類に残した。 |
| [2005.08582](https://arxiv.org/abs/2005.08582)<br>Quantum Machine Learning in High Energy Physics | Cross-Topic Overviews | Classification and Regression | 本文の主な例は、焼きなましによる事象分類と、量子グラフネットワークによるトラック再構成である。生成モデルは「今後の応用」の節で扱われる。 |
| [INSPIRE 2085107](https://inspirehep.net/literature/2085107)<br>Challenges and opportunities in quantum machine learning for … | Cross-Topic Overviews | Classification and Regression | QML によるデータ解析の展望で、ほかのグループには及ばない。本文は未確認。 |

最初の 3 件は、ゲージ理論の時間発展アルゴリズムとコストを扱う。同種の quant-ph/0510027、2002.11146、2107.12769、2608.16783 は、もともと Real-Time Dynamics にある。

## 3. 規則と名称の変更

| 変更 | 場所 |
|---|---|
| グループ名を Quantum Simulation から Simulation of Quantum Systems に変更 | `NUPAQIS.yaml`、`NUPAQIS_CATEGORIES.yaml`、`CONTRIBUTING.md`、`make_nupaqis.py`、提案 JSON |
| 完結した時間発展アルゴリズムは、動力学の計算結果がなくても Real-Time Dynamics に置く | `CONTRIBUTING.md`、Real-Time Dynamics の説明文 |
| 1 つのグループに収まる総説は、最も多く扱う項目に置く | `CONTRIBUTING.md`、Cross-Topic Overviews の説明文 |
| 目的による分類は計算分野だけに適用し、センサーは装置別のままとする | `CONTRIBUTING.md`、`NUPAQIS_CATEGORIES.yaml` のコメント |
| `QIS_Methods` に使えるタグを 5 つに限定 | `CONTRIBUTING.md`、`NUPAQIS_METHODS.yaml`、`make_nupaqis.py`、`web/descriptions.html` |
| 5 つ以外のタグを検査でエラーにする | `.github/scripts/validate_yaml.py` |
| Tensor Networks と Analog Quantum Simulation の解説を新しく書いた | `NUPAQIS_METHODS.yaml` |
| 量子ウォークの解説を Quantum Sampling の説明文へ移した | `NUPAQIS_CATEGORIES.yaml` |

## 4. 計算方式のタグ

`QIS_Methods` には、計算をどの方式で行うかを表す 5 つのタグだけを使う。どれも再編前は独立した分類項目だった。計算分野の論文にタグがなければ、5 つのどれにも当たらないという意味になる。

| タグ | `0e9cd09` | `377d341` |
|---|---|---|
| Variational Quantum Algorithms (VQA) | 84 | 102 |
| Tensor Networks | 55 | 55 |
| Quantum Annealing | 29 | 31 |
| Analog Quantum Simulation | 28 | 29 |
| Continuous-Variable and Photonic Computing | 11 | 11 |

### 追加したタグ（20 件の論文に 21 個）

根拠の欄は、そのタグを要旨と本文のどちらで確かめたかを示す。

| タグ | 論文 | 題名 | 根拠 |
|---|---|---|---|
| Variational Quantum Algorithms (VQA) | [2005.08582](https://arxiv.org/abs/2005.08582) | Quantum Machine Learning in High Energy Physics | 本文 |
| Variational Quantum Algorithms (VQA) | [2007.06868](https://arxiv.org/abs/2007.06868) | A Quantum Graph Neural Network Approach to Particle Track Reconstruction | 本文 |
| Variational Quantum Algorithms (VQA) | [2101.11132](https://arxiv.org/abs/2101.11132) | Quantum Generative Adversarial Networks in a Continuous-Variable Architecture to … | 本文 |
| Variational Quantum Algorithms (VQA) | [2110.06933](https://arxiv.org/abs/2110.06933) | Style-based quantum generative adversarial networks for Monte Carlo events | 本文 |
| Variational Quantum Algorithms (VQA) | [2201.01547](https://arxiv.org/abs/2201.01547) | Quantum integration of elementary particle processes | 規則による（要旨にあるのは生成ネットワークの使用まで） |
| Variational Quantum Algorithms (VQA) | [2205.15003](https://arxiv.org/abs/2205.15003) | Running the Dual-PQC GAN on noisy simulators and real quantum hardware | 要旨 |
| Variational Quantum Algorithms (VQA) | [2302.12906](https://arxiv.org/abs/2302.12906) | Generative Invertible Quantum Neural Networks | 本文 |
| Variational Quantum Algorithms (VQA) | [2304.14439](https://arxiv.org/abs/2304.14439) | Quantum Generative Adversarial Networks For Anomaly Detection In High Energy Physics | 本文 |
| Variational Quantum Algorithms (VQA) | [2305.07284](https://arxiv.org/abs/2305.07284) | A Full Quantum Generative Adversarial Network Model for High Energy Physics … | 本文 |
| Variational Quantum Algorithms (VQA) | [2401.03023](https://arxiv.org/abs/2401.03023) | Loop Feynman integration on a quantum computer | 要旨 |
| Variational Quantum Algorithms (VQA) | [INSPIRE 2785199](https://inspirehep.net/literature/2785199) | Improving Noisy Hybrid Quantum Graph Neural Networks for Particle Decay Tree … | 要旨 |
| Variational Quantum Algorithms (VQA) | [2405.06620](https://arxiv.org/abs/2405.06620) | Steps Toward Quantum Simulations of Hadronization and Energy-Loss in Dense Matter | 本文 |
| Variational Quantum Algorithms (VQA) | [2410.12650](https://arxiv.org/abs/2410.12650) | Towards Designing Scalable Quantum-Enhanced Generative Networks for Neutrino Physics … | 本文 |
| Variational Quantum Algorithms (VQA) | [2411.01641](https://arxiv.org/abs/2411.01641) | Lorentz-Equivariant Quantum Graph Neural Network for High-Energy Physics | 本文 |
| Variational Quantum Algorithms (VQA) | [2411.13520](https://arxiv.org/abs/2411.13520) | Quantum Attention for Vision Transformers in High Energy Physics | 本文 |
| Variational Quantum Algorithms (VQA) | [INSPIRE 2866934](https://inspirehep.net/literature/2866934) | Charged particle tracking with quantum graph neural networks | 要旨（量子層を含むネットワークを学習） |
| Variational Quantum Algorithms (VQA) | [2506.09862](https://arxiv.org/abs/2506.09862) | Guided Graph Compression for Quantum Graph Neural Networks | 本文 |
| Variational Quantum Algorithms (VQA) | [INSPIRE 3065063](https://inspirehep.net/literature/3065063) | Particle Identification at STCF DTOF Detector Based on Classical/Quantum … | 要旨（量子畳み込み層を含むネットワークを学習） |
| Quantum Annealing | [1908.04475](https://arxiv.org/abs/1908.04475) | Charged particle tracking with quantum annealing-inspired optimization | 要旨（D-Wave 2X での結果を含む） |
| Quantum Annealing | [2005.08582](https://arxiv.org/abs/2005.08582) | Quantum Machine Learning in High Energy Physics | 本文 |
| Analog Quantum Simulation | [1712.02054](https://arxiv.org/abs/1712.02054) | Equivalence principle and quantum mechanics: quantum simulation with entangled … | 要旨（光子の伝搬で粒子の運動を模擬） |

### 外したタグ（13 種類）

個々の技法を表すタグで、`0e9cd09` の時点で使われていたものである。「主な置き場所」は、該当する論文が最も多い主分類を示す。

| タグ | 件数 | 主な置き場所 | 論文 |
|---|---|---|---|
| Noise Mitigation | 19 | Error Control（6 件） | [2007.03663](https://arxiv.org/abs/2007.03663)、[2010.03571](https://arxiv.org/abs/2010.03571)、[2011.04097](https://arxiv.org/abs/2011.04097)、[2111.02982](https://arxiv.org/abs/2111.02982)、[2203.01478](https://arxiv.org/abs/2203.01478)、[2205.00864](https://arxiv.org/abs/2205.00864)、[2211.02684](https://arxiv.org/abs/2211.02684)、[2305.02361](https://arxiv.org/abs/2305.02361)、[1910.01969](https://arxiv.org/abs/1910.01969)、[2401.13048](https://arxiv.org/abs/2401.13048)、[2402.00840](https://arxiv.org/abs/2402.00840)、[2410.02412](https://arxiv.org/abs/2410.02412)、[2411.07778](https://arxiv.org/abs/2411.07778)、[2412.07844](https://arxiv.org/abs/2412.07844)、[2501.10831](https://arxiv.org/abs/2501.10831)、[2503.00607](https://arxiv.org/abs/2503.00607)、[2506.05757](https://arxiv.org/abs/2506.05757)、[2511.03253](https://arxiv.org/abs/2511.03253)、[2601.04345](https://arxiv.org/abs/2601.04345) |
| Amplitude Amplification | 8 | Search and Combinatorial Optimization（6 件） | [1908.08949](https://arxiv.org/abs/1908.08949)、[2104.11583](https://arxiv.org/abs/2104.11583)、[2105.08703](https://arxiv.org/abs/2105.08703)、[INSPIRE 1976537](https://inspirehep.net/literature/1976537)、[2204.06496](https://arxiv.org/abs/2204.06496)、[2209.08914](https://arxiv.org/abs/2209.08914)、[2311.00766](https://arxiv.org/abs/2311.00766)、[2401.16208](https://arxiv.org/abs/2401.16208) |
| Quantum Generative Adversarial Networks | 7 | Generative Modeling（5 件） | [2101.11132](https://arxiv.org/abs/2101.11132)、[2103.15470](https://arxiv.org/abs/2103.15470)、[2110.06933](https://arxiv.org/abs/2110.06933)、[2201.01547](https://arxiv.org/abs/2201.01547)、[2205.15003](https://arxiv.org/abs/2205.15003)、[2304.14439](https://arxiv.org/abs/2304.14439)、[2305.07284](https://arxiv.org/abs/2305.07284) |
| Quantum Walks | 4 | Quantum Sampling（3 件） | [2109.13975](https://arxiv.org/abs/2109.13975)、[2203.10018](https://arxiv.org/abs/2203.10018)、[2207.10694](https://arxiv.org/abs/2207.10694)、[2502.14374](https://arxiv.org/abs/2502.14374) |
| Amplitude Estimation | 4 | Numerical Integration and Statistical Inference（3 件） | [2201.01547](https://arxiv.org/abs/2201.01547)、[2401.03023](https://arxiv.org/abs/2401.03023)、[2401.16208](https://arxiv.org/abs/2401.16208)、[2502.14374](https://arxiv.org/abs/2502.14374) |
| Annealing-Inspired Optimization | 3 | Search and Combinatorial Optimization（3 件） | [1908.04475](https://arxiv.org/abs/1908.04475)、[2402.14718](https://arxiv.org/abs/2402.14718)、[2410.14233](https://arxiv.org/abs/2410.14233) |
| Quantum Error Correction | 3 | Error Control（2 件） | [2109.01953](https://arxiv.org/abs/2109.01953)、[2112.05186](https://arxiv.org/abs/2112.05186)、[2605.17457](https://arxiv.org/abs/2605.17457) |
| Basis Truncation | 3 | Representations and Encodings（3 件） | [2406.10120](https://arxiv.org/abs/2406.10120)、[2504.00273](https://arxiv.org/abs/2504.00273)、[2509.12549](https://arxiv.org/abs/2509.12549) |
| Quantum Associative Memory | 2 | Benchmarking and Resource Estimation（2 件） | [1902.00498](https://arxiv.org/abs/1902.00498)、[2011.11848](https://arxiv.org/abs/2011.11848) |
| Reinforcement Learning | 2 | Reinforcement Learning（2 件） | [2209.11044](https://arxiv.org/abs/2209.11044)、[2511.04856](https://arxiv.org/abs/2511.04856) |
| Quantum Approximate Optimization Algorithm (QAOA) | 2 | Search and Combinatorial Optimization（2 件） | [2310.10255](https://arxiv.org/abs/2310.10255)、[2407.09056](https://arxiv.org/abs/2407.09056) |
| Classical Shadows | 1 | Equilibrium Properties and Spectra（1 件） | [2306.08885](https://arxiv.org/abs/2306.08885) |
| Harrow-Hassidim-Lloyd (HHL) Algorithm | 1 | Search and Combinatorial Optimization（1 件） | [2308.00619](https://arxiv.org/abs/2308.00619) |

この整理で、35 件の論文からタグがなくなった。Quantum Approximate Optimization Algorithm (QAOA) と Quantum Generative Adversarial Networks の論文には、すべて VQA のタグがある。

## 5. 論文種別を補った総説（17 件）

これらは `Paper_Type` が空で、ウェブ上では「Research paper」と表示されていた。

| 論文 | 題名 | 種別 |
|---|---|---|
| [1602.03776](https://arxiv.org/abs/1602.03776) | Lattice gauge theories simulations in the quantum information era | Review |
| [1911.00003](https://arxiv.org/abs/1911.00003) | Simulating Lattice Gauge Theories within Quantum Technologies | Review |
| [2005.08582](https://arxiv.org/abs/2005.08582) | Quantum Machine Learning in High Energy Physics | Review |
| [2011.11478](https://arxiv.org/abs/2011.11478) | Quantum Machine Learning and its Supremacy in High Energy Physics | Review |
| [2107.04769](https://arxiv.org/abs/2107.04769) | Standard Model Physics and the Digital Quantum Revolution: Thoughts about the … | Review |
| [INSPIRE 2091037](https://inspirehep.net/literature/2091037) | Quantum Computing Applications in Future Colliders | Review |
| [2302.00467](https://arxiv.org/abs/2302.00467) | Review on Quantum Computing for Lattice Field Theory | Review |
| [2404.06298](https://arxiv.org/abs/2404.06298) | Quantum Simulating Nature's Fundamental Fields | Review |
| [2408.11741](https://arxiv.org/abs/2408.11741) | Quantum-centric Supercomputing for Physics Research | Review |
| [2508.03126](https://arxiv.org/abs/2508.03126) | New computational methods in lattice gauge theory -- quantum computation and tensor … | Review |
| [2510.04207](https://arxiv.org/abs/2510.04207) | Quantum computing for heavy-ion physics: near-term status and future prospects | Review |
| [2510.26293](https://arxiv.org/abs/2510.26293) | Preparations for Quantum Computing in Hadron Physics | Review |
| [2511.16713](https://arxiv.org/abs/2511.16713) | Quantum artificial intelligence for pattern recognition at high-energy colliders: … | Review |
| [2203.04902](https://arxiv.org/abs/2203.04902) | Tensor networks for High Energy Physics: contribution to Snowmass 2021 | Whitepaper |
| [2204.03381](https://arxiv.org/abs/2204.03381) | Quantum Simulation for High Energy Physics | Whitepaper |
| [2209.06786](https://arxiv.org/abs/2209.06786) | Snowmass Computational Frontier: Topical Group Report on Quantum Computing | Whitepaper |
| [2307.03236](https://arxiv.org/abs/2307.03236) | Quantum Computing for High-Energy Physics: State of the Art and Challenges. Summary … | Whitepaper |

2408.11741、2508.03126、2510.04207 は会議講演の報告である。内容が概観なので Review とした。2307.03236 は作業部会のロードマップなので Whitepaper とした。

## 6. 変えなかったものと残る課題

**検討したうえで分類を変えなかった論文**

| 論文 | クロスチェック時の主分類 | 変えなかった理由 |
|---|---|---|
| [2211.10497](https://arxiv.org/abs/2211.10497)<br>Efficient quantum implementation of 2+1 U(1) lattice gauge theories … | Quantum Circuits and Subroutines | 時間発展の回路も与えるが、主な内容は演算子の標本点の取り方と近似回路の改良である。 |
| [2312.05344](https://arxiv.org/abs/2312.05344)<br>Quantum Algorithms for Simulating Nuclear Effective Field Theories | Benchmarking and Resource Estimation | 要旨は、必要な量子資源の見積もりを目的に掲げている。 |
| [2603.15820](https://arxiv.org/abs/2603.15820)<br>Quantum simulation of lattice gauge theories coupled to fermionic … | Representations and Encodings | ゲージ場の正則化が主題で、回路は基本ゲートの構成にとどまる。 |
| [2205.15551](https://arxiv.org/abs/2205.15551)<br>Simulation of Lindblad equations for quarkonium in the quark-gluon … | Open Quantum Systems and Decoherence | リンドブラッド方程式の性質と近似の妥当性を調べている。2402.06607 と同じ扱いにする余地はある。 |
| [2102.12260](https://arxiv.org/abs/2102.12260)<br>Imaginary Time Propagation on a Quantum Chip | Equilibrium Properties and Spectra | 虚時間発展の算法を提案する論文で、State Preparation Protocols とも読める。 |
| [2011.11478](https://arxiv.org/abs/2011.11478)<br>Quantum Machine Learning and its Supremacy in High Energy Physics | Cross-Topic Overviews | 題名は QML だが、本文はトラック再構成と最適化を中心に扱い、複数のグループにまたがる。 |

**残る課題**

- **タグを付けるか迷う論文が 3 件ある。** INSPIRE 3104432 は、要旨から回路の学習方法が分からない。2308.09123 と 2605.01099 は変分原理を使うが、パラメータ付き回路の最適化ではない。どれも VQA を付けていない。
- **種別が空の総説が、ほかの項目にも残っている。** 題名か要旨から総説、白書、講義録、展望記事と分かるものは、1503.02312、1807.01294、2203.07091、2203.07117、2301.00342、2305.01150、2312.14190、2401.07708、2509.12549 である。
- **題名だけで分類した論文が 2 件ある。** INSPIRE 3114784 と 3115286 で、INSPIRE に要旨がない。
- クロスチェック時点では生成元がなく、提案 PDF の更新を保留した。再検討時に生成元を加え、PDF も更新した。

## 7. 件数の変化

| グループ | 項目 | 主分類 | 副分類 |
|---|---|---|---|
| Simulation of Quantum Systems | Equilibrium Properties and Spectra | 50 → **49** | 6 |
| Simulation of Quantum Systems | Real-Time Dynamics | 86 → **90** | 7 |
| Simulation of Quantum Systems | Matrix Elements and Correlation Functions | 26 | 4 |
| Simulation of Quantum Systems | Quantum Sampling | 10 | 0 |
| Quantum Machine Learning | Classification and Regression | 43 → **45** | 1 → **2** |
| Quantum Machine Learning | Representation Learning and Anomaly Detection | 8 → **9** | 1 |
| Quantum Machine Learning | Generative Modeling | 12 | 1 |
| Quantum Machine Learning | Reinforcement Learning | 2 | 0 |
| Quantum Search, Optimization and Estimation | Search and Combinatorial Optimization | 21 | 0 |
| Quantum Search, Optimization and Estimation | Numerical Integration and Statistical Inference | 6 | 0 |
| Quantum Computing Methods | Representations and Encodings | 42 | 1 → **2** |
| Quantum Computing Methods | State Preparation Protocols | 11 → **12** | 3 |
| Quantum Computing Methods | Quantum Circuits and Subroutines | 15 → **13** | 0 |
| Quantum Computing Methods | Simulator and System Design | 19 | 0 |
| Quantum Computing Methods | Error Control | 10 | 1 |
| Quantum Computing Methods | Benchmarking and Resource Estimation | 20 → **18** | 3 → **5** |
| Cross-Topic Overviews | （単独） | 22 → **20** | 0 |
| 合計 | | 403 → **404** | |

主分類か副分類が計算分野にある論文は 405 件から 406 件になった。計算分野を主分類とする 404 件のうち、タグがあるのは 209 件、ないのは 195 件である。

## 8. 確認の範囲と方法

- 417 件の判定理由をすべて読み、INSPIRE に要旨がある 415 件を、5 つのタグそれぞれのキーワードで検索した。一致した箇所を読んで採否を決め、迷うものは要旨全体を読んだ。
- 要旨に手がかりがない場合、この方法では付け漏れを見つけられない。
- 要旨で決まらない論文は、arXiv の本文を検索して確かめた。本文の通読はしていない。
- `NUPAQIS.yaml` と提案 JSON の分類とタグは、417 件すべてで一致する。
- README、`BY_NUPA`、`BY_QIS`、`NUPAQIS.bib`、ヒートマップ、QIS の件数グラフ、年別グラフ、`NUPAQIS.pdf` を、修正後の分類から生成し直した。`NUPAQIS.bib` と論文一覧の差分には、INSPIRE 側で更新された書誌情報（掲載誌、巻号、題名の表記など）も含まれる。

書式の検査は `python .github/scripts/validate_yaml.py`、変更の確認は `git diff 0e9cd09 377d341 -- NUPAQIS.yaml` でできる。
