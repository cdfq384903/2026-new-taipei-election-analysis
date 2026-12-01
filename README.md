# 2010–2026 新北市政治版圖變遷研究

本專案整理新北市歷屆選舉、人口遷徙、年齡、教育程度與村里界資料，並保存 Phase 07–15 的主要整合表、統計模型與研究報告。核心問題是比較 2014 與 2026 年市長選舉的票差變化，並以 2010、2018、2022 年作歷史對照。

研究期間為 2010–2026 年；人口遷徙資料涵蓋 2015 年 12 月至 2026 年 10 月。這是一項回顧性、區域層級的探索研究，不是選舉預測，也不能用區域統計直接推論個別選民的投票原因。

完整研究結果與限制請閱讀 [`report_and_code/Phase15_新北市政治版圖變遷研究報告.md`](report_and_code/Phase15_新北市政治版圖變遷研究報告.md)。

## 現有資源

### `raw/01_population_and_supplemental/`

共 515 個已解壓檔案，包含：

- 村里戶數與單一年齡人口資料；
- 各村里教育程度資料；
- 選舉人數資料；
- 2024 年版村里界圖資。

人口年齡資料約涵蓋 2014 年 4 月至 2026 年 10 月，教育程度資料涵蓋 2013–2025 年。原始的兩份 RAR 已在解壓後移除，因此目前保留的是已解壓資料，不是原始 RAR 的無損封存副本。

### `raw/02_migration/`

包含 2015 年 12 月至 2026 年 10 月的 131 個月人口遷徙 CSV。原始 `雙北遷入遷出統計表.tar` 因超過 GitHub 100 MB 單檔限制，不納入版本庫；其內容已解壓為上述月資料。

### `raw/03_elections/`

共 16 份主要選舉原始檔，包含：

- 2014、2018、2026 年新北市長村里級 PDF；
- 2022 年市長 CSV；
- 2010、2014、2018、2022、2026 年市議員 CSV；
- 2012、2016、2020、2024 年不分區政黨票 CSV；
- 2024 年總統與立法委員相關 PDF／XLSX。

### `processed/`

共 27 份衍生資料，保存 Phase 07–15 的主要整合結果，包括：

- 行政區及村里層級選舉—遷徙面板；
- 年齡、教育與選舉整合樣本；
- 相關、偏相關及空間模型輸出；
- 臺北淨移入與 2024 年國民黨政黨票的新增相關及條件模型；
- 2014–2026 票數與 Shapley 分解；
- 歷史標準化及反事實情境；
- 市長與市議員選舉比較。

Phase 12 沒有獨立輸出檔；這不代表相關文字研究不存在。

### `report_and_code/`

- `Phase15_新北市政治版圖變遷研究報告.md`：正式研究報告；
- `phase15_reproduce.py`：核心結果複核程式；
- `analyze_kmt_migration.py`：重建國民黨政黨票與臺北淨移入分析；
- `phase15_validation_log.txt`：核心結果與新增國民黨分析的複核執行紀錄；
- `generate_figures.py`：由現有整合表重建報告中的七張統計圖；
- `figures/`：報告引用的PNG圖檔。

報告附錄仍以兩份原始 RAR 作為部分人口資料的來源索引；這兩份 RAR 現已移除，相關已解壓資料則保留在 `raw/01_population_and_supplemental/`。

## 快速驗證

需要 Python 3。單純檢查檔案完整性不需要額外套件：

```bash
python verify_and_reproduce.py
```

目前預期結果：

```text
56 files verified (SHA-256).
```

執行 Phase 15 核心結果複核前，先安裝分析套件：

```bash
python -m pip install pandas numpy statsmodels
python verify_and_reproduce.py --reproduce
```

重新產生報告圖表：

```bash
python -m pip install pandas numpy matplotlib
python report_and_code/generate_figures.py
```

重建新增的國民黨遷入相關、年齡控制偏相關及 WLS／HC3 模型：

```bash
python -m pip install pandas numpy scipy
python report_and_code/analyze_kmt_migration.py
```

若系統可執行 `pdftotext`，程式還會逐區核對 2014、2018、2026 年市長 PDF；沒有 `pdftotext` 時會跳過 PDF 核對，其餘 CSV、分解與模型檢查仍會執行。

## 複核內容

`phase15_reproduce.py` 目前會檢查：

- 2014、2018、2026 年全市及 29 區市長票數彙總；
- 2022 年市長原始 CSV；
- 五屆市議員與四屆不分區政黨票的行政區彙總；
- 24 種替換順序的 Shapley 票數分解；
- 市長—議員差距（RMCG）恆等式；
- W2 與 S2 兩個主要 WLS／HC3 模型。

這些檢查確認既有核心數值能由現存資料重算，但不等於完整重建 Phase 01–14。

## 完整性清單的範圍

`MANIFEST.csv` 共有 56 筆，記錄相對路徑、檔案大小及 SHA-256，涵蓋：

- `raw/03_elections/` 的 16 份選舉原始檔；
- `raw/02_migration/` 的一份代表性月檔；
- `processed/` 的 27 份主要衍生檔；
- `report_and_code/` 的報告、複核程式、國民黨遷入分析程式、製圖程式、七張圖及紀錄。

`raw/01_population_and_supplemental/` 的 515 個已解壓檔案目前未逐一列入 `MANIFEST.csv`，因此執行完整性檢查通過時，不代表這 515 個檔案均已接受 SHA-256 驗證。

`ARCHIVE_MEMBERS.csv` 保存兩份已移除 RAR 與未納入 Git 的 TAR 之歷史內部索引；它是封存目錄索引，不是版本庫現存檔案清單。

## 可重現範圍與限制

目前可以重現的是 Phase 15 所列的核心票數、分解、恆等式、兩個主要模型，以及新增的國民黨遷入相關與條件模型。以下內容不能由本專案逐步完整重建：

- Phase 01–14 的完整 ETL 流程；
- 2010 年市長原始報表；
- 已移除 RAR 本身及其中未另行保存的附件；
- 全部歷史村里邊界；
- 2012 年政黨票選舉人數；
- 原空間共變異矩陣及全部排列檢定；
- 候選人好感度、政治人物評價、所得及個人層級投票調查。

人口遷徙是累計人次淨額，不是仍居住當地的人口存量；戶籍人口也不等於選舉人。研究中的顯著性、相關係數與 R² 均不應解讀為已識別的因果效果。

## 主要公開資料入口

- [中央選舉委員會選舉資料庫](https://db.cec.gov.tw/)
- [內政部戶政司](https://www.ris.gov.tw/)
- [政府資料開放平臺](https://data.gov.tw/)
- [Taiwan Votes 資料下載](https://www.taiwanvotes.tw/download/)

部分本地選舉 CSV 是研究早期取得的匯出資料；目前沒有保存每一份檔案的完整下載紀錄。正式引用或對外發表前，建議再向官方來源核對檔案版本與引用頁碼。
