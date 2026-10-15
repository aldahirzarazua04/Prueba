# Academic and applied research: predictive methods for small and mid-sized fashion/apparel retailers (overstock, demand-supply mismatch, stockouts, inventory inaccuracy)

Research note (October 2026). Method: about 20 web searches. Every WebFetch of full texts failed with DNS errors (arxiv.org, mdpi.com, aisel, run.unl.pt, uv.cl), so most findings come from abstracts, repository metadata and search snippets. Numbers that only appeared in secondary sources are marked as such. No figure below was invented. Anything I could not verify is listed under Gaps.

## Q1. Which studies apply forecasting/ML to SME fashion retailers with measurable results?

### Takeaway
Peer-reviewed studies of fashion SMEs specifically are scarce. The best documented case is a medium-sized Brazilian clothing company (XGBoost vs. moving average, AMCIS 2024 / RELCASI / FGV). The rest of the SME evidence is mostly master's theses: a single clothing store in Rome, a Chilean garment maker, Peruvian and Spanish theses. Most rigorous papers with quantified business impact (Zara, Rue La La, the Nunalie/VISUELLE data, Myntra, a US footwear chain) study large or mid-to-large firms. Their methods carry over to SMEs, but their impact figures do not.

### Cited Findings

**SME / mid-sized cases**
- **Medium-sized Brazilian clothing company (FGV group; AMCIS 2024 SPAN-LACAIS track; journal version in RELCASI vol. 17 iss. 1; also EMAC 2024 and an FGV thesis titled "Sales forecasting with machine learning: a hybrid approach for the dynamic fashion sector"):**
  - The study compares XGBoost with the company's conventional moving-average forecast.
  - XGBoost reduces total and absolute quantity errors and adapts better to changing market conditions.
  - The moving average does better on *percentage* errors and when sales are stable.
  - A hybrid "IF" model that combines the two often beats both. The authors recommend combining methods.
  - Exact error percentages were not visible in the snippets.
  - Sources: [AIS eLibrary RELCASI](https://aisel.aisnet.org/relcasi/vol17/iss1/6); [AMCIS 2024](https://aisel.aisnet.org/amcis2024/span_lacais/span_lacais/3); [FGV repository](https://repositorio.fgv.br/items/106ee19d-386a-475a-8437-7095f6940410); [EMAC 2024 proceedings](https://proceedings.emac-online.org/pdfs/A2024-119078.pdf)
- **"Kilt" clothing store, Rome (Nova SBE master's work project, 2024):**
  - Uses store sales history from 2009 to 2023 and tests several regression models. Random Forest worked best.
  - The thesis projects 2024 profit at about 2.2M vs. 1.4M in 2023. This is a projection, not a measured impact; treat it with caution.
  - Source: [RUN – Univ. Nova de Lisboa](https://run.unl.pt/handle/10362/178808)
- **Confecciones Butka, Chile (thesis, Universidad de Valparaíso, 2017) [Latin America]:**
  - A garment maker whose central problem was demand prediction. Poor forecasts caused stockouts, which cut profits and service level.
  - Methods and metrics could not be retrieved (the fetch failed).
  - Source: [Repositorio UV](https://repositoriobibliotecas.uv.cl/bitstreams/d466bed8-e395-4e92-8975-d9c69be8c5de/download)
- **Clothing and footwear distributor, Lima (PUCP thesis, 2020) [Latin America]:**
  - Inventory management covering demand planning, forecasts and their error levels, and ABC classification.
  - Source: [Tesis PUCP](https://tesis.pucp.edu.pe/bitstreams/01f6e6bf-0d2e-4c1a-85fd-58caee4a8559/download)
- **Peruvian SME point-of-sale data (UPEU thesis, 2026; not apparel-specific) [Latin America]:**
  - Compares Prophet, XGBoost and a decision tree using MAE, RMSE and sMAPE.
  - The models performed statistically equivalently. The author favors interpretable, low-cost models for SMEs.
  - Source: [Repositorio UPeU](https://repositorio.upeu.edu.pe/bitstreams/8459d6a9-7928-42a3-ad59-c46edb87f371/download)
- **Spanish fashion store network (Comillas ICAI/ICADE thesis) [Spain]:**
  - Compares ARIMA and Prophet over three winter seasons of data from a typical fashion company. The aim is a tool any firm in the sector can use.
  - Source: [Repositorio Comillas](https://repositorio.comillas.edu/jspui/handle/11531/23193?mode=full)
- **Mexican SME forecasting review (RIDE, 2022) [Latin America]:**
  - Recommends Holt-Winters and ARIMA for SMEs because they need only historical sales.
  - Source: [RIDE](https://mail.ride.org.mx/index.php/RIDE/article/download/1203/3556)
- **Ecuadorian textile firm aggregate plan [Latin America]:**
  - Uses time-series forecasting in Forecast Pro and picks the method with the lowest error.
  - Source: [Uniandes EPISTEME](https://revista.uniandes.edu.ec/ojs/index.php/EPISTEME/article/download/1073/506?inline=1)
- **Systematic review of production planning in Latin American textiles (LACCEI 2022, UPN Lima):**
  - Identifies demand forecasting as the foundation of production planning in the sector.
  - Source: [LACCEI 2022](https://laccei.org/LACCEI2022-BocaRaton/full_papers/FP196.pdf)
- **Iraqi fashion retailer (MDPI *Forecasting*, 2026):**
  - Two-stage model: a Random Forest classifier predicts whether demand occurs, then RF, GBM, XGBoost or LightGBM regressors predict how much.
  - Two-stage XGBoost was the most accurate. Results are reported in WRMSSE, not MAPE.
  - Firm size was not confirmed.
  - Source: [MDPI Forecasting 8(4):56](https://www.mdpi.com/2571-9394/8/4/56)
- **Turkish fashion retail firm with hundreds of stores (ITU master's thesis):**
  - Compares classical econometric methods with ML for short-term demand forecasting.
  - Source: [ITU Polen](https://polen.itu.edu.tr/items/13356f4f-dc1d-4cc9-8c9d-6c05386c7b7a)
- **German fashion discounter with more than 1,000 small branches (arXiv 0804.1412 and 0804.1414, 2008):**
  - Most products are never replenished, and size demand varies by branch.
  - Proposes the "Top-Dog Index" to measure how consistent size distributions are in pre-pack orders. The index was tested in a field study with parallel blind testing.
  - Size-level demand turned out to be fairly stable over time, so historical size data is useful.
  - Sources: [arXiv 0804.1412](https://arxiv.org/pdf/0804.1412); [arXiv 0804.1414](https://arxiv.org/pdf/0804.1414)

**Larger-firm studies with real data (methodological reference)**
- **Loureiro, Miguéis et al. (2018), *Decision Support Systems* (DOI 10.1016/j.dss.2018.08.010):**
  - Deep neural network that forecasts sales of new individual products for future seasons. Data come from a Portuguese fashion retailer and support purchasing decisions.
  - Inputs are product physical attributes plus domain experts' opinions.
  - Benchmarked against decision trees, random forest, SVR, ANN and linear regression. The deep model did well but was not clearly better than random forest on some metrics.
  - Source: [DSS record](https://datalearner.com:8443/academic/journal-papers/0167-9236/volumes-and-issues/276/paper-detail/4589)
- **Kharfan, Chan & Efendigil (Annals of Operations Research; MIT CTL thesis):**
  - Point-of-sale data from a US footwear retailer, used to forecast newly launched seasonal products with no history.
  - Tailoring the forecasting process to product characteristics (clustering, then ML) beat a one-size-fits-all approach.
  - Sources: [MIT DSpace](https://dspace.mit.edu/handle/1721.1/136919); [MIT CTL executive summary](https://ctl.mit.edu/sites/ctl.mit.edu/files/theses/executive_summary_v05.18.pdf)
- **Craparotta, Thomassey & Biolatti (2019), *Int. J. Computational Intelligence Systems* 12(2):1537–1546:**
  - Siamese neural network for long-term item-level forecasts of new products from SKU attributes. Tested on data from a European fashion retailer.
  - Source: [Atlantis Press](https://www.atlantis-press.com/article/125924347)
- **Sleiman, Thomassey et al. (2022):**
  - Framework that combines K-means clustering, random-forest classification and regression to correct sales profiles during COVID-19. Data from a French omnichannel fashion retailer.
  - Source: [PMC9672634](https://pmc.ncbi.nlm.nih.gov/articles/PMC9672634)
- **Online fashion case study (arXiv 2305.14406, 2023, Zalando-type large e-tailer):**
  - Transformer-based model vs. LightGBM and others, with MAPE reported.
  - A naive baseline was "quite competitive" at a one-week horizon.
  - Source: [arXiv 2305.14406](https://arxiv.org/pdf/2305.14406)
- **Giri & Chen (2022), *Forecasting* (MDPI) 4(2):**
  - Weekly sales of new apparel items are forecast by matching each item to clusters of existing products. Clusters are built from sales profiles and image similarity.
  - The authors call the test results "promising"; the snippets showed no numeric figures.
  - Source: [IDEAS/RePEc](https://ideas.repec.org/a/gam/jforec/v4y2022i2p31-581d843396.html)

**Benchmark cases (brief reference)**
- **Zara – Caro & Gallien (2010), *Operations Research* 58(2):257–273; Gallien et al. (2010), *Interfaces*:**
  - Store-replenishment model that uses store managers' forecasts.
  - A controlled field experiment showed a 3–4% sales increase.
  - The two papers disagree on revenue: *Interfaces* gives about $233M (2007) and $353M (2008); *Operations Research* gives $275M (2007).
  - Sources: [IDEAS](https://ideas.repec.org/p/mit/sloanp/39810.html); [INFORMS Interfaces](https://pubsonline.informs.org/doi/fpi/10.1287/inte.1090.0472)
- **Rue La La – Ferreira, Lee & Simchi-Levi (2016), *MSOM* 18(1):69–88:**
  - Machine learning (regression trees) estimates lost sales and forecasts demand for first-time products. A multi-product price optimizer accounts for reference prices.
  - Field experiment: about 9.7% revenue increase in the test group (90% CI 2.3%–17.8%), with little change in units sold.
  - Won the 2014 INFORMS Revenue Management and Pricing (RM&P) Practice Award.
  - Sources: [IDEAS](https://ideas.repec.org/a/inm/ormsom/v18y2016i1p69-88.html); [Harvard DASH PDF](https://dash.harvard.edu/bitstream/1/26964422/1/ferreira,lee,simchi-levi_analytics-for-an-online-retailer.pdf); [HBS Working Knowledge](https://www.library.hbs.edu/working-knowledge/how-do-you-predict-demand-and-set-prices-for-products-never-sold-before)

### Inferences
- The SME evidence points to simple baselines (moving average, Holt-Winters, ARIMA, Prophet) staying competitive. Gradient boosting (XGBoost) tends to help with *absolute/total* error, and hybrids are the safest choice.
- The Brazilian, Peruvian UPEU and arXiv 2305.14406 results all agree on this.
- Measured business impact (inventory cut, lost sales, markdowns) from real fashion SMEs is essentially missing from peer-reviewed literature. Quantified impacts come from large firms (Zara +3–4% sales; Rue La La +9.7% revenue).

### Gaps
- No peer-reviewed SME fashion study I found reports both accuracy (MAPE/WAPE) and measured inventory or markdown reduction.
- Exact error figures for the Brazilian study, the Butka thesis and the Kilt thesis could not be retrieved (full-text fetch failed).
- The Loureiro et al. author list beyond the first author was not confirmed from the search results.
- No Mexican or Colombian apparel-SME forecasting thesis with quantified results was found. The Colombian hits were feasibility studies only.

## Q2. Which methods work best for fashion's short life cycles, new products without history, sizes/colors, and seasonality?

### Takeaway
For new products with no history, the evidence favors analogue or attribute-based approaches: clustering similar past products, then ML regression on attributes. The newer multimodal deep models (product image, text attributes, Google Trends) currently lead the VISUELLE benchmark at a WAPE of about 52–55%. Errors that high show new-item forecasts stay very uncertain. For sizes, the common approach is to forecast at style level and then apply a size curve, because size-level series are sparse. For intermittent SKU-store demand, TSB/SBA variants generally beat plain Croston. I found no apparel-specific Croston study.

### Cited Findings

**VISUELLE benchmark**
- VISUELLE is the de facto benchmark for new-fashion-product forecasting:
  - 5,577 products from the Italian fast-fashion company Nunalie, sold in 100 stores, October 2016 to December 2019.
  - Each product comes with an image, category, fabric and colour tags, weekly sales and Google Trends series.
  - Source: [arXiv survey 2501.10324](https://arxiv.org/html/2501.10324v1)
- VISUELLE 2.0 (Skenderi, Joppi, Denitto, Cristani, CVPR Workshops 2022):
  - 5,355 products over six seasons, plus anonymized loyalty-card histories for 667,086 customers.
  - Targets short-observation forecasting, where only a few weeks of sales exist.
  - Adding image data improved long-term forecasts over time-series-only models: WAPE improved by 8.2% and MAE by 7.7%.
  - Sources: [CVF Open Access](https://openaccess.thecvf.com/content/CVPR2022W/CVFAD/papers/Skenderi_The_Multi-Modal_Universe_of_Fast-Fashion_The_Visuelle_2.0_Benchmark_CVPRW_2022_paper.pdf); [arXiv 2204.06972](https://arxiv.org/abs/2204.06972v1)
- GTM-Transformer (Skenderi et al., "Well Googled is Half Done", later in *Journal of Forecasting*):
  - Combines Google Trends with image and metadata features, using a non-autoregressive decoder.
  - The original paper reports about a 1.5% WAPE improvement from adding Google Trends.
  - Secondary source: WAPE 55.2% (MAE 30.2) vs. 59.0% for a cross-attention RNN. Later variants reach 52.4% (GTM with a POP signal) and 52.6% (MuQAR).
  - Sources: [arXiv 2109.09824](https://arxiv.org/abs/2109.09824); [position paper arXiv 2211.04798](https://arxiv.org/pdf/2211.04798)
- Ekambaram et al. (2020), KDD '20, pp. 3110–3118:
  - Attention-based multimodal encoder-decoder models that use image, attributes and external factors (holidays, weather, discounts). Better than k-NN baselines.
  - A leaderboard lists MAE 32.1 on VISUELLE for the cross-attention RNN. I did not check this figure against the paper.
  - Sources: [IBM Research](https://research.ibm.com/publications/attention-based-multi-modal-new-product-sales-time-series-forecasting); [Papers with Code](https://astro.paperswithcode.com/paper/attention-based-multi-modal-new-product-sales)

**Other new-product approaches**
- Singh et al. (2019), "Fashion Retail: Forecasting Demand for New Items":
  - Large Indian e-tailer data. Forecasts new items from attributes and embeddings.
  - I did not retrieve its metrics.
  - Source: [ar5iv 1907.01960](https://ar5iv.arxiv.org/html/1907.01960)
- Clustering plus classification for new items:
  - Thomassey & Happiette (2007), *Applied Soft Computing*: neural clustering and classification for new apparel items (citation only).
  - Thomassey (2010), *IJPE*: sales forecasts as a key success factor in the clothing supply chain (citation only).
  - Source: [MDPI Forecasting 4(2):31 reference list](https://www2.mdpi.com/2571-9394/4/2/31)
- Loureiro et al. (2018) found that random forest on product attributes plus expert opinion was about as good as deep nets for new products. [DSS](https://datalearner.com:8443/academic/journal-papers/0167-9236/volumes-and-issues/276/paper-detail/4589)

**Sizes**
- An MIT project found size-level forecast error higher than style-level error, with fringe sizes driving disproportionate variability. The firm's existing method matched or beat the alternatives tested. [MIT DSpace 1721.1/104400](https://dspace.mit.edu/handle/1721.1/104400?show=full)
- Size distributions at a fashion discounter were fairly stable over time (Top-Dog Index). [arXiv 0804.1412](https://arxiv.org/pdf/0804.1412)
- A 2024 Politecnico di Torino master's thesis addresses demand forecasting for size-curve optimization in luxury retail. [PoliTo webthesis](https://webthesis.biblio.polito.it/31774)

**Seasonality**
- A production study comparing seven methods found that seasonal models beat non-seasonal ones; multiplicative Holt-Winters was chosen. [ESPRINT](https://rei.esprint.tech/index.php/esprint-investigacion/article/download/322/620/849)

**Intermittent demand (non-apparel evidence)**
- Doszyn (2020), more than 16,000 items: TSB beat other methods overall, while Croston and SBA were worst, even below SES and moving average. SBA was best for erratic and smooth items. [ERSJ](https://ersj.eu/journal/1723)
- Aalto University thesis (16,000 SKUs): no method was clearly better on accuracy measures, but Croston gave service levels 1% above SES and 1.4% above SBA. [Aalto](https://epub.lib.aalto.fi/fi/ethesis/id/14276)

**Newsvendor-type allocation**
- Zara's model is a stochastic, newsvendor-like store-allocation optimization fed by store managers' forecasts. [IDEAS](https://ideas.repec.org/p/mit/sloanp/39810.html)

### Inferences
- For an SME with no image pipeline, a practical sequence is:
  1. Cluster or analogue past styles by attributes and price.
  2. Run a tree-based regressor (RF or XGBoost) on attributes for pre-season buying.
  3. Re-forecast after 2–4 weeks of sales (the short-observation setting).
  4. Split by size using historical size curves at store-cluster level.
- A newsvendor-style quantity decision then uses the forecast error distribution.
- The roughly 50%+ WAPE on VISUELLE means safety buffers and early-season replenishment or reallocation matter as much as model choice.
- Method rankings flip with the metric: percentage error vs. absolute error, accuracy vs. service level. SMEs should evaluate models on inventory outcomes, not only MAPE.

### Gaps
- No apparel-specific study comparing Croston/SBA/TSB was found.
- Original-paper metric tables for GTM-Transformer, Ekambaram et al. and Singh et al. were not verified first-hand.
- No peer-reviewed study of size-curve *prediction* accuracy at SMEs was found.

## Q3. What does the evidence say about inventory record inaccuracy and its fixes (RFID, cycle counting) in apparel SMEs?

### Takeaway
Inventory record inaccuracy (IRI) is pervasive. DeHoratius & Raman found 65% of about 370,000 records inaccurate in a 37-store retailer. Item-level RFID studies in apparel (University of Arkansas / Auburn RFID Lab with Dillard's, Bloomingdale's, JCPenney; Project Zipper) report accuracy rising from about 63–65% to 95% or more, out-of-stocks falling by up to 50%, and much faster cycle counts. All of this evidence comes from large department-store chains. I found no SME-specific apparel IRI or RFID study.

### Cited Findings

**IRI literature**
- DeHoratius & Raman (2008), "Inventory Record Inaccuracy: An Empirical Analysis," *Management Science* 54(4):627–641:
  - 65% of nearly 370,000 records across 37 stores of one retailer were inaccurate.
  - 26.4% of the variance lies between product categories and only 2.7% between stores.
  - Auditing practices reduce IRI; store complexity and distribution structure increase it.
  - Source: [IDEAS](https://ideas.repec.org/a/inm/ormnsc/v54y2008i4p627-641.html)
- Raman, DeHoratius & Ton (2001), *California Management Review*: the same 65% figure from a leading retailer, with execution failures tied to profit losses of more than 10%. [CMR](https://cmr.berkeley.edu/2001/05/43-3-execution-the-missing-link-in-retail-operations/)
- DeHoratius, Mersereau & Schrage, "Retail Inventory Management When Records Are Inaccurate," *MSOM* (DOI 10.1287/msom.1070.0203): models inventory decisions that account for record inaccuracy. [INFORMS](https://pubsonline.informs.org/doi/references/10.1287/msom.1070.0203)
- Open-access Brazilian study on the impacts of IRI and cycle counting on distribution-center performance (*Production*, SciELO). [SciELO](https://www.scielo.br/j/prod/a/m5fWPJPb6sYv74PhTDJbnKw/)

**RFID field studies**
- Hardgrave, Aloysius & Goyal (2013), "RFID-Enabled Visibility and Retail Inventory Record Inaccuracy: Experiments in the Field," *POM*:
  - The AMCIS 2009 version ran daily physical counts of 337 SKUs in 13 stores over 23 weeks.
  - RFID visibility significantly reduced inaccuracy.
  - Sources: [AMCIS 2009](https://aisel.aisnet.org/amcis2009/479); [SUFE abstract](https://academicnewsletter.sufe.edu.cn/info/405740)
- Dillard's item-level RFID study (Hardgrave et al., 2009, ITRI WP146; men's jeans):
  - Baseline: 17% of categories had wrong system counts (6% understated, 11% overstated).
  - The study argues accuracy brings fewer out-of-stocks, less safety stock and better forecasting, but I found no measured out-of-stock figure.
  - Trade press criticized the methodology for being unclear.
  - Sources: [Auburn ITRI-WP146](https://rfid.auburn.edu/files/2021/02/ITRI-WP146-0409.pdf); [Auburn Dillard's page](https://htmlscript.auburn.edu/under-development/rfid/papers/pages/Item-LevelRFIDforApparelTheDillardsRFIDInitiative.php); [SCDigest](https://www.scdigest.com/assets/On_Target/09-06-02-3.php)
- Bloomingdale's test (University of Arkansas):
  - Inventory accuracy improved by more than 27% over 13 weeks.
  - RFID cycle counting reached 4,767 items per hour vs. 209 with barcodes, a 96% cut in counting time.
  - Sources: [UArk news](https://news.uark.edu/articles/14256/new-study-shows-rfid-significantly-improves-item-level-inventory-accuracy); [RFID Journal](https://www.rfidjournal.com/?p=81707)
- 2009 RFID Research Center work with Bloomingdale's, Dillard's and JCPenney: tracking apparel items with RFID raised store inventory accuracy from about 65% to 95% or better. [Supply Chain Dive / Auburn coverage](https://supplychaindive.com/news/RFID-100-accurate-ROI-Auburn/539449); [Auburn ITRI-WP151](https://rfid.auburn.edu/files/2021/02/ITRI-WP151-0410.pdf)
- Project Zipper (Auburn RFID Lab and GS1 US, 2018):
  - RFID raises accuracy from an average of 63% to 95%, cuts out-of-stocks by up to 50% and cuts cycle-count time by 96%.
  - Order accuracy reaches 99.9% with RFID; without it, 69% of inbound orders contained errors.
  - Sources: [Just Style](https://www.just-style.com/news/rfid-can-help-brands-achieve-near-100-order-accuracy/); [Supply Chain Dive](https://supplychaindive.com/news/RFID-100-accurate-ROI-Auburn/539449)
- Bertolini, Bottani, Romagnoli & Vignali (2015), *Int. J. RF Technologies* 6(4):225–246: field assessment of the inventory accuracy RFID reaches for fashion-retail store counts (Italian). [IRIS Unimore](https://iris.unimore.it/handle/11380/1188598)

### Inferences
- DeHoratius & Raman found most IRI variance between product categories, not stores. An SME could therefore target cycle counting at high-error categories (ABC/category-based counting) rather than counting everything.
- Inaccurate records corrupt the sales history used for forecasting: phantom stock hides stockouts. Fixing records (RFID or targeted cycle counts) is a precondition for ML forecasting.
- Correcting for lost sales, as Ferreira et al. did, is the forecasting-side counterpart.
- RFID cost-benefit for small boutiques is not shown by the literature. All the RFID evidence comes from large chains.

### Gaps
- No study of IRI or RFID in apparel *SMEs* specifically was found, Latin American ones included.
- The 65%→95% vs. 63%→95% figures come from different studies (2009 Arkansas vs. 2018 Project Zipper). The original PDFs were not opened to confirm exact baselines.
- The Bloomingdale's 27% figure is described as "accuracy improved by 27 percent"; whether that is percentage points or relative was not clarified.
- No measured out-of-stock reduction was found in the Dillard's report snippets.
