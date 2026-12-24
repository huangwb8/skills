# 社区常见的机器味线索

这份清单用于定位“像模型写的”表达，不是禁词表，也不能单凭命中判断作者是否使用了 AI。一个词在技术、学术或特定语域中有准确含义时应保留。只有当词语同时承担空泛夸张、套话铺垫或重复包装的功能，才考虑改成原文已有的具体对象、动作和结果。

## 反复出现的英文词

公开词表、编辑器和讨论中重复出现较多的词包括：

`delve`、`tapestry`、`realm`、抽象用法的 `landscape`、`robust`、`seamless`、`leverage`、`harness`、`unlock`、`underscore`、`showcase`、`pivotal`、`crucial`、`intricate`、`nuanced`、`comprehensive`、`transformative`、`vibrant`、`holistic`、`utilize`、`facilitate`、`foster`、`meticulous`、`elevate`、`empower`、`streamline`、`testament`、`paramount`、`journey`、`synergy`、`ecosystem`、`paradigm`、`revolutionary`、`groundbreaking`、`unprecedented`。

这些词的共同问题通常不是字面错误，而是用评价或气势替代了“具体做了什么、依据是什么、改变了什么”。例如，`robust solution` 需要说明稳定性、容错范围或测试结果；`seamless integration` 需要说明哪一步不再需要人工处理。没有这些信息时，优先使用原文已有的普通动词和可核对的结果。

## 反复出现的英文短语

- `delve into`、`in the realm of`、`in today's fast-paced world`、`in the ever-evolving ...`。
- `it's worth noting`、`it's important to note`、`it should be noted that`、`needless to say`。
- `harness the power of`、`unlock the potential of`、`a testament to`、`plays a crucial/pivotal role`。
- `in conclusion`、`in summary`、`overall`、`at the end of the day`。
- `not X but Y`、`not only X but also Y`、`it's not about X, it's about Y`。
- `I hope this helps`、`Certainly!`、`As an AI` 等未清理的聊天回复残留。

短语比单词更值得优先检查，因为它们常常同时带来铺垫、假对立和结尾套话。真实的对比、总结、免责声明或模型身份说明仍按语义保留。

## 中文表达的处理重点

中文社区通常讨论“模板化”和“空泛”，并没有一份可当作统计结论的统一禁词表。实际编辑中较容易产生机器感的表达包括“值得注意的是”“需要指出的是”“综上所述”“从某种意义上说”“随着……发展”“在……背景下”“一方面……另一方面……”“不仅……而且……”“这表明”“这意味着”“可以看出”“有助于”“赋能”“抓手”“闭环”“生态”“路径”“范式”“底座”“提升解像度”。它们只有在确实承担信息功能时才保留。

`边界` 也不应成为默认的抽象名词。若它指的是适用范围、条件、责任、权限、阈值或停止规则，应写出对应的具体内容，例如“只处理已标注的段落”“在样本量达到 200 后停止”“由主 Agent 汇总结果”。若一段反复出现“明确边界、守住边界、边界清晰、划清边界”，但读者仍不知道谁在什么条件下做什么，说明词语掩盖了实际内容。此时改成“范围”“条件”“责任”“限制”或直接写动作，不能机械替换每一个 `边界`。

## 使用方法

1. 先看词语在句中是否有可核对的对象、动作或结果。
2. 只有空泛评价、营销气势、套话铺垫或模型回复残留时才标记为机器味线索。
3. 优先删除没有信息作用的铺垫，或用原文已有的普通动词替换，不凭空补充证据。
4. 复查词语替换是否改变了范围、条件、证据强度、责任、承诺或专业含义。

## 来源与证据边界

以下材料的交集可用于建立候选清单。它们是编辑社区的观察、公开词表或研究结果，不构成作者身份判定，也不支持把单个词列为普遍禁用词。

- Wikipedia 的 `Signs of AI writing` 汇总了 `delve`、`tapestry`、`landscape`、`robust`、`showcase`、`pivotal`、`underscore` 等词及固定句式。<https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing>
- Hacker News 讨论的 `LLM Writing Tropes.md` 及其词表集中讨论 `delve`、`tapestry`、`realm`、`robust`、`streamline`、`harness` 和 `it's worth noting`。<https://news.ycombinator.com/item?id=47291513> <https://tropes.fyi/tropes-md>
- GitHub 上的 Tellsign、is-this-ai-slop、AI Slop Library 和 Slop Check 以可检查的规则收录上述词语、固定短语和结构习惯。<https://github.com/ctkrug/tellsign> <https://github.com/didrod205/is-this-ai-slop> <https://github.com/clements23/ai-slop-library> <https://github.com/guoziyu415/slop-check>
- Kobak 等人对生物医学论文中的 excess vocabulary 进行统计，报告 `delve` 等词在 LLM 辅助文本中显著上升。<https://arxiv.org/abs/2406.07016>
- 语法和修辞风格研究提示，模型文本的识别线索还包括参与结构、名词化、三项并列和句长节奏，不能只靠词表。<https://arxiv.org/abs/2410.16107>
