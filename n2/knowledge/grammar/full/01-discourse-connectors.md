# N2 全量语法：话题、连接和篇章衔接

本页 28 条。所有条目都来自 `shared/community/data/grammar/**`，中文说明为学习化改写或翻译缓存。

### hanabira-n2-0001：A あるいは B

- 来源：`hanabira-n2-0001` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 話題転換・補足`
- 接续：`Phrase A + あるいは + Phrase B`
- 核心判断：表示替代方案； “A 或 B”、“A 或 B”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：同组连接词：追加、转折、总结、换话题。
- 例句：今日は映画を見るあるいはショッピングをする予定です。
  - 中文：今天，我计划要么看电影，要么去购物。
- 小测：看到 `A あるいは B`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0002：A。おまけに B。

- 来源：`hanabira-n2-0002` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Sentence A + おまけに  + Sentence B`
- 核心判断：表示除了A之外，还有B； “而且”、“此外”、“不仅”、“而且”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：彼は遅刻した。おまけに宿題も忘れた。
  - 中文：他迟到了。而且，他忘了做作业。
- 小测：看到 `A。おまけに B。`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0004：A。しかも B。

- 来源：`hanabira-n2-0004` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Statement A + 。しかも + Statement B。`
- 核心判断：表达附加信息； “而且”、“此外”、“而且”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：この料理は美味しいです。しかも、安いです。
  - 中文：这道菜很好吃。而且，它很便宜。
- 小测：看到 `A。しかも B。`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0005：A。したがって B。

- 来源：`hanabira-n2-0005` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 因果・条件の接続`
- 接续：`A + したがって + B`
- 核心判断：表达因果关系； “因此”、“因此”、“所以”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：原因结果：あげく、あまり、からこそ、ものだから。
- 例句：今日は雨が降っています。したがって、傘を持って行きましょう。
  - 中文：今天下雨了。因此，我们带上雨伞吧。
- 小测：看到 `A。したがって B。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0006：A すなわち B。

- 来源：`hanabira-n2-0006` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 言い換え・要約`
- 接续：`Phrase A + すなわち + Phrase B`
- 核心判断：表示A与B等价； ‘换句话说’、‘即’、‘也就是说’。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：同组连接词：追加、转折、总结、换话题。
- 例句：私は立派な成果を出したい、すなわち、成功したいのです。
  - 中文：我想要取得伟大的成果，换句话说，我想要成功。
- 小测：看到 `A すなわち B。`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0007：A。すると B。

- 来源：`hanabira-n2-0007` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 因果・条件の接続`
- 接续：`A (Sentence) + すると + B (Sentence)`
- 核心判断：表示当动作A完成后，接着进行动作或事件B； '那么'，'当'，'如果'。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：同组连接词：追加、转折、总结、换话题。
- 例句：電話をかけると、彼女が出ました。
  - 中文：当我打电话时，她接听了。
- 小测：看到 `A。すると B。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0009：A。そこで B。

- 来源：`hanabira-n2-0009` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 因果・条件の接続`
- 接续：`A + そこで + B`
- 核心判断：表示“因此”或“因为那样”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：原因结果：あげく、あまり、からこそ、ものだから。
- 例句：明日は試験があります。そこで今晩勉強しようと思います。
  - 中文：明天有考试。因此，我打算今晚学习。
- 小测：看到 `A。そこで B。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0011：A。それで B。

- 来源：`hanabira-n2-0011` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 因果・条件の接続`
- 接续：`Sentence A +。それで+ Sentence B。`
- 核心判断：表达一系列事件或因果关系； '然后'，'所以'，'因为那样'。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：原因结果：あげく、あまり、からこそ、ものだから。
- 例句：昨日は雨が降っていた。それで公園に行かなかった。
  - 中文：昨天下雨了。所以，我没有去公园。
- 小测：看到 `A。それで B。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0012：A。それでも B。

- 来源：`hanabira-n2-0012` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 逆接・修正`
- 接续：`A (situation) + 。それでも + B (action or thought)`
- 核心判断：表达“即便如此”、“尽管如此”、“仍然”或“但是”；用于对比两个陈述。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：让步逆接：ても、にもかかわらず、とはいえ、ものの。
- 例句：今日は日曜日です。それでも、仕事に行かなければなりません。
  - 中文：今天是星期天。尽管如此，我还是得去上班。
- 小测：看到 `A。それでも B。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0013：A。それなのに B。

- 来源：`hanabira-n2-0013` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 逆接・修正`
- 接续：`A。それなのに B。`
- 核心判断：表达两种情况或事实之间的对比或矛盾； “尽管”、“尽管”、“但仍然”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：让步逆接：ても、にもかかわらず、とはいえ、ものの。
- 例句：彼は頭がいい。それなのに、試験に落ちた。
  - 中文：他很聪明。尽管如此，他还是没能通过考试。
- 小测：看到 `A。それなのに B。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0014：A。それなら B。

- 来源：`hanabira-n2-0014` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 因果・条件の接続`
- 接续：`Situation A (sentence) + 。それなら + Situation B (sentence)`
- 核心判断：表达“如果是这样的话”；用于显示基于给定情况的逻辑结果或决定。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：同组连接词：追加、转折、总结、换话题。
- 例句：試験が近い。それなら、もっと勉強しなければならない。
  - 中文：考试马上就要到了。既然如此，我就必须多学习。
- 小测：看到 `A。それなら B。`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0016：A。だが B。

- 来源：`hanabira-n2-0016` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 逆接・修正`
- 接续：`Sentence A + だが + Sentence B`
- 核心判断：表达相反的想法或陈述； '但是'，'然而'。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：让步逆接：ても、にもかかわらず、とはいえ、ものの。
- 例句：このレストランは値段が高い。だが、味はとてもいい。
  - 中文：这家餐厅很贵。但是，味道却非常好。
- 小测：看到 `A。だが B。`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0017：A。ただB。

- 来源：`hanabira-n2-0017` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 逆接・修正`
- 接续：`Sentence A + ただ + Sentence B`
- 核心判断：表达两种情况的对比； ‘虽然’、‘但是’、‘然而’。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：让步逆接：ても、にもかかわらず、とはいえ、ものの。
- 例句：彼は頭がいい。ただ、努力はあまりしない。
  - 中文：他很聪明；然而，他并没有付出太多努力。
- 小测：看到 `A。ただB。`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0018：A。ただしB。

- 来源：`hanabira-n2-0018` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 因果・条件の接続`
- 接续：`Statement A + ただし + Condition B`
- 核心判断：向语句添加条件或例外； “但是”、“假设”、“但仅当”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：同组连接词：追加、转折、总结、换话题。
- 例句：この部屋を使ってもいいです。ただし、使った後で掃除してください。
  - 中文：你可以使用这个房间。但使用后请务必清理干净。
- 小测：看到 `A。ただしB。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0021：A。ということは B。

- 来源：`hanabira-n2-0021` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 因果・条件の接続`
- 接续：`A + ということは + B`
- 核心判断：表达“如果 A，则意味着 B”或“A 意味着 B”的含义。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：こと系：ことだ、ことなく、ことから、ことだから。
- 例句：彼女が泣いている。ということは何か悲しいことがあったに違いない。
  - 中文：她在哭。这意味着一定发生了悲伤的事情。
- 小测：看到 `A。ということは B。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0022：A。というのは B。

- 来源：`hanabira-n2-0022` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 言い換え・要約`
- 接续：`[Statement A]。というのは、[Statement B]。`
- 核心判断：用于对A作出解释或提供附加信息； '也就是说'，'换句话说'。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：同组连接词：追加、转折、总结、换话题。
- 例句：彼は非常に疲れています。というのは、昨夜、車で遠くまで行ってきたためです。
  - 中文：他很累。也就是说，因为他昨晚坐车走了很远的路。
- 小测：看到 `A。というのは B。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0023：A。なおB。

- 来源：`hanabira-n2-0023` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`A (sentence) + なお + B (sentence)`
- 核心判断：提供附加信息； ‘而且’、‘此外’、‘此外’。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：明日は休みです。なお、月曜日も休みです。
  - 中文：明天是假期。此外，周一也是假期。
- 小测：看到 `A。なおB。`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0024：A。もっとも B。

- 来源：`hanabira-n2-0024` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 逆接・修正`
- 接续：`Clause A + もっとも + Clause B`
- 核心判断：表达相反的意见或事实； ‘虽然’、‘但是’、‘然而’。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：让步逆接：ても、にもかかわらず、とはいえ、ものの。
- 例句：彼は頭がいい。もっとも、勉強も大切だ。
  - 中文：他很聪明。不过，学习也很重要。
- 小测：看到 `A。もっとも B。`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0025：A。要するに B。

- 来源：`hanabira-n2-0025` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`core`；priority `1`；分组 `discourse_connectors / 言い換え・要約`
- 接续：`A。要するに B。`
- 核心判断：当将 A 重述或总结为 B 时，表达“简而言之”、“简而言之”或“总结”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：看连接词承担追加、转折、总结、条件还是话题转换功能。
- 易混：同组连接词：追加、转折、总结、换话题。
- 例句：このプロジェクトは成功しました。要するに、私たちのチームは素晴らしい仕事をしました。
  - 中文：这个项目很成功。简而言之，我们的团队做得很好。
- 小测：看到 `A。要するに B。`，先写出它连接的前后内容，再判断是否符合“看连接词承担追加、转折、总结、条件还是话题转换功能。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0029：Noun を はじめ

- 来源：`hanabira-n2-0029` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Noun + をはじめ`
- 核心判断：意思是“开始于”、“包括”、“不仅......而且”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：日本料理をはじめ、さまざまな料理がこのレストランで楽しめます。
  - 中文：您可以在这家餐厅享用日本料理等各种菜肴。
- 小测：看到 `Noun を はじめ`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0030：Noun を はじめとして

- 来源：`hanabira-n2-0030` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Noun + をはじめとして`
- 核心判断：表示“开始于”、“开始于”或“包括”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：東京をはじめとして、日本にはたくさんの観光スポットがあります。
  - 中文：以东京为首，日本有很多旅游胜地。
- 小测：看到 `Noun を はじめとして`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0031：Noun を はじめとする Noun

- 来源：`hanabira-n2-0031` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Noun1 を はじめとする Noun2`
- 核心判断：表示一个群体的代表性例子； “开始于”、“包括”、“例如”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：彼はフランス語をはじめとする外国語が話せる。
  - 中文：他会说外语，首先是法语。
- 小测：看到 `Noun を はじめとする Noun`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0133：～のみならず～も (〜nomi narazu 〜mo)

- 来源：`hanabira-n2-0133` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Verb-casual + のみならず + (も), い-Adjective + のみならず + (も), な-Adjective + のみならず + (も), Noun + のみならず + (も)`
- 核心判断：不仅……而且；也。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：彼は英語のみならず、フランス語も話せます。
  - 中文：他不仅会说英语，还会说法语。
- 小测：看到 `～のみならず～も (〜nomi narazu 〜mo)`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0137：～ばかりか〜も (〜bakari ka 〜 mo)

- 来源：`hanabira-n2-0137` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Noun/Verb/Adjective + ばかりか + Noun/Verb/Adjective + も`
- 核心判断：表达“不仅……而且”；强调某事的程度。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：彼はかわいいばかりか、賢くもある。
  - 中文：他不仅可爱而且聪明。
- 小测：看到 `～ばかりか〜も (〜bakari ka 〜 mo)`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0143：～はもとより (〜wa moto yori)

- 来源：`hanabira-n2-0143` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Noun1 + はもとより, Noun2 + も`
- 核心判断：表示某事是显而易见的，同时还有别的事。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：英語はもとより、スペイン語も勉強しています。
  - 中文：我不仅在学习英语，还在学习西班牙语。
- 小测：看到 `～はもとより (〜wa moto yori)`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0157：～も～ば～も～ (〜mo〜ba〜mo〜)

- 来源：`hanabira-n2-0157` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Noun/Verb/Adjective + も + (Verb/Adjective in ば-form) + も + (Verb/Adjective)`
- 核心判断：列出适用于同一主题的多个属性或操作：“两者……并且……”、“不仅……而且……”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：彼は勉強もできればスポーツもできる。
  - 中文：他擅长学习，也擅长运动。
- 小测：看到 `～も～ば～も～ (〜mo〜ba〜mo〜)`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0159：～やら～やら (〜yara〜yara)

- 来源：`hanabira-n2-0159` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 話題転換・補足`
- 接续：`Verb-casual + やら, い-Adjective + やら, な-Adjective + やら, Noun + やら`
- 核心判断：表达各种项目或动作，“诸如……之类的事情”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：宿題やら掃除やら、やることがたくさんある。
  - 中文：我有很多事情要做，比如作业和打扫卫生。
- 小测：看到 `～やら～やら (〜yara〜yara)`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。

### hanabira-n2-0176：～上に (〜ue ni)

- 来源：`hanabira-n2-0176` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`
- 状态：`reference`；priority `2`；分组 `discourse_connectors / 追加・列挙`
- 接续：`Verb-plain + 上に, い-Adjective + 上に, な-Adjective + な上に, Noun + の上に`
- 核心判断：表达“此外”、“此外”、“不仅……而且”。
- 语义边界：它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。
- 考试信号：先判断前后句是追加、转折、总结、换话题还是选择关系。
- 易混：追加列举：おまけに、しかも、なお、をはじめ。
- 例句：彼は頭がいい上に、スポーツも得意です。
  - 中文：除了聪明之外，他还擅长运动。
- 小测：看到 `～上に (〜ue ni)`，先写出它连接的前后内容，再判断是否符合“先判断前后句是追加、转折、总结、换话题还是选择关系。”。
- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。
