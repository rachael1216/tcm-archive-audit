# Gui Zhi Jia Ge Gen Tang and ma huang

This historical case tracks whether the ingredient **ma huang** (麻黃) is included in readings of **Gui Zhi Jia Ge Gen Tang** (桂枝加葛根湯). The normalized claim combines aligned formula readings. The sources remain individually attributable, and the query concerns their historical wording.

| Occurrence | Attribution and locator | Evidence and coding |
| --- | --- | --- |
| `recipe` ($r$) | Received *Shang Han Lun*, vol. 2, clause 14 in modern numbering, formula 3. The ingredient list after the case wording contains `麻黃`. | The list attests inclusion. The artifact does not assign authorship of this individual entry to Zhang Zhongjing. |
| `note` ($d$) | Lin Yi and colleagues, identified by `臣億等謹按`, beside the same formula. The key phrases are `恐非本意` and `恐是桂枝中但加葛根耳`. | The editors acknowledge the printed ingredient and doubt its place in the intended formula. Their alternative reading supplies a negative sign only in the dissent-inclusive coding. Their acknowledgment repeats the recipe evidence. |
| `fang` ($f$) | Fang Youzhi, *Shang Han Lun Tiao Bian*, vol. 1, clauses 55–56. Clause 55 rejects inserting the *Ge Gen Tang* formula. The next clause refers back to the previous formula and gives the reason `以其無麻黃` (because it lacks ma huang). | Fang's explicit characterization supplies a negative sign in both codings. The referent is the preceding *Gui Zhi Jia Ge Gen Tang* reading in his discussion of the cross-reference in clause 56. |

The matching clause wording `項背強几几反汗出惡風者桂枝加葛根湯主之` anchors the alignment between Song clause 14 and Fang clause 55. The full context of the editorial note distinguishes the target from the similarly named *Ge Gen Tang* mentioned in vol. 3. Fang's explanation for his preferred cross-reference is read together with his replacement in clause 55. A missing word alone supplies no negative evidence. The two Song-layer occurrences use separate graph names so their textual roles remain visible even when both share a withdrawal block.

- The recipe and the note's opening appear on PDF page 78. The note ends at the top right of page 79. A typed transcription gives another way to read both passages. [*Yingyin Shanghan Lun* facsimile, Nanjing University of Chinese Medicine Library copy](https://upload.wikimedia.org/wikipedia/commons/6/63/SSID-12624062_%E5%BD%B1%E5%8D%B0%E5%82%B7%E5%AF%92%E8%AB%96.pdf#page=78), [typed transcription](https://leeyuming.com/wp-content/uploads/2018/06/%E3%80%8A%E5%82%B7%E5%AF%92%E8%AB%96%E3%80%8B%E5%8E%9F%E6%96%87%E6%9D%8E%E5%AE%87%E9%8A%98%E5%8D%9A%E5%A3%AB%E6%A0%A1%E5%B0%8D.pdf#page=2).
- For Fang, see the [Siku Quanshu edition, Wikisource transcription, vol. 1, clauses 五五 and 五六](https://zh.wikisource.org/zh-hant/%E5%82%B7%E5%AF%92%E8%AB%96%E6%A2%9D%E8%BE%A8_(%E5%9B%9B%E5%BA%AB%E5%85%A8%E6%9B%B8%E6%9C%AC)/%E5%8D%B701). The author is identified on the page as `明　方有執　撰`. The checked revision is 763088.

## Reproduction

Run `python case/check_sparql.py` from the project root to check all 24 coding and view combinations.
