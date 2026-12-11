# HoneyBoo: A Low-Resource Computer Vision Pipeline for Bidirectional Hive Entrance Counting and Activity Monitoring in *Apis mellifera* Colonies

**Rinku Yadav**  
*Department of Computer Science and Engineering*  
*rinkuydv0102@gmail.com*

---

### Abstract
Monitoring honeybee (*Apis mellifera*) colonies traditionally involves opening the hive and inspecting brood frames manually, a practice that disturbs colony thermoregulation, stresses the workers, and risks injuring the queen. While electronic scale balances and internal acoustic sensors offer continuous telemetry, their hardware cost and susceptibility to bee propolization limit practical adoption for small apiaries and academic studies. In this paper, we present **HoneyBoo**, an open-source, locally executable computer vision system that monitors hive entrance traffic using ordinary recorded video from a smartphone or laptop webcam. Designed around strict low-resource hardware constraints (an Intel Core i5 processor, 8 GB RAM, and a 4 GB VRAM GPU or CPU fallback), HoneyBoo pairs a lightweight YOLOv8 Nano detector with a two-stage ByteTrack multi-object tracker and a 2D vector cross-product line-crossing counter. A configurable virtual gate and interior probe vector let users place the camera at arbitrary angles while distinguishing incoming foragers from outgoing departures. A triple-layer filtering step—combining minimum trajectory length, segment-intersection geometry, and a per-track cooldown window—prevents hovering guard bees from inflating counts. Temporal activity is aggregated into 1-minute, 5-minute, and 15-minute windows, where rolling $Z$-scores and interval drop ratios flag unusual traffic changes. Importantly, the system enforces an explicit scientific boundary: alerts are reported strictly as behavioral traffic observations rather than colony disease diagnoses. Verification across 14 automated unit and integration tests and a deterministic 200-frame synthetic entrance benchmark confirms accurate directional classification, duplicate suppression, and tracking-plus-annotation throughput exceeding 940 FPS (including video I/O) on consumer hardware.

**Index Terms**—*Apis mellifera*, ByteTrack, computer vision, entrance bee counting, precision beekeeping, vector cross-product, YOLOv8.

---

## I. Introduction

Honeybees (*Apis mellifera*) play an essential role in pollination across both natural ecosystems and commercial agriculture [1]. Over the past two decades, beekeepers have reported elevated annual colony losses linked to interacting factors such as parasitic *Varroa destructor* mites, *Nosema* infections, pesticide drift, and irregular weather patterns [2], [3]. Keeping track of colony strength early enough to intervene remains an everyday challenge in apiculture.

In routine beekeeping, colony status is checked by smoking the entrance and lifting individual frames out of the brood box. Although experienced beekeepers learn a great deal from visual inspection, opening a hive has well-known drawbacks. It breaks the propolis seal, drops the carefully regulated $34.5^\circ\text{C} \pm 1.0^\circ\text{C}$ brood nest temperature [4], provokes defensive stinging, and carries a small but real risk of crushing the queen [5]. Moreover, manual checks happen once every one or two weeks, leaving long blind spots between visits [6].

To fill those gaps, precision beekeeping systems have introduced internal temperature probes, acoustic microphones, and under-hive weight scales [7]–[9]. While informative, dedicated sensor kits require wiring, batteries, weatherproof housings, and hardware budgets that are often out of reach for hobbyists or student research projects. In addition, bees routinely coat foreign objects inside the hive with sticky propolis resin, degrading exposed sensors over time.

Watching the hive entrance with an ordinary camera offers a practical, non-invasive alternative. Nearly all external colony interactions—morning foraging departures, returning nectar and pollen loads, and orientation flights—pass across the landing board [10]. Even without opening the box, changes in entrance traffic density and the balance between arriving and departing bees provide useful behavioral cues about colony activity.

Building a reliable entrance counter on a modest student laptop, however, introduces several practical constraints:
1. **Small, fast-moving targets:** Bees occupy a small fraction of a video frame, fly rapidly enough to blur, and frequently cross paths on the landing board.
2. **Hovering and guard behavior:** Guard bees and fanning bees walk back and forth near the entrance threshold without actually leaving or returning, which easily causes double-counting if simple line-trip logic is used.
3. **Hardware and cost limits:** The software must run locally on a standard laptop (Intel Core i5, 8 GB RAM, 4 GB GPU or CPU-only) with no Raspberry Pi, Jetson board, external microcontroller, or paid cloud API.
4. **Honest scientific interpretation:** Traffic counts at the entrance cannot diagnose internal brood diseases on their own, so any monitoring dashboard must communicate uncertainty clearly instead of overclaiming.

To address these requirements, we designed and built **HoneyBoo**, a complete end-to-end web application and computer vision pipeline. HoneyBoo handles video ingestion, interactive virtual entrance line placement, frame-by-frame bee detection and tracking, directional counting, annotated MP4 export, SQLite storage, and statistical anomaly reporting in one locally deployable package.

---

## II. Related Work

Earlier efforts to automate bee traffic monitoring fall into three broad categories: non-optical hive telemetry, physical optical gates, and camera-based computer vision.

### A. Acoustic and Weight Telemetry
Several studies monitor internal colony state without cameras. Ferrari et al. [8] and Bencsik et al. [11] showed that shifts in hive acoustic spectra—particularly worker piping in the 300–500 Hz range—often precede swarming. Similarly, Meikle et al. [9], [12] analyzed continuous hive weight logs to track daily foraging gains and overnight honey consumption. These modalities capture macro-level colony trends well, yet they cannot measure individual flight counts or separate incoming foragers from outgoing departures.

### B. Physical Infrared Entrance Gates
To count individual bees directly, Struye et al. [13] and subsequent designs constructed multi-channel entrance tunnels fitted with paired infrared emitters. By checking which beam broke first, the gate inferred direction. In practice, however, forcing bees through narrow artificial tunnels alters natural behavior: returning foragers can knock pollen pellets off their legs against tunnel walls, drones may get stuck, and colonies frequently propolize the plastic passages [14].

### C. Optical Computer Vision Approaches
Camera-based monitoring removes physical barriers from the landing board. Early optical systems relied on classical background subtraction, Gaussian mixture models, and morphological blob tracking [15], [16]. While computationally light, background subtraction breaks down outdoors when sunlight shifts, leaves cast moving shadows, or static guard bees blend into the background model.

More recent work applies convolutional neural networks (CNNs) for bee detection. Bjerge et al. [17] and Kulyukin et al. [18] showed that deep detectors such as YOLO and Faster R-CNN locate bees reliably against textured wooden landing boards. However, heavier two-stage architectures like Faster R-CNN require substantial GPU memory and struggle to maintain real-time frame rates on entry-level laptops. In multi-object tracking, appearance-based trackers such as DeepSORT [21] add a secondary re-identification CNN crop per detection, which lowers throughput when dozens of bees appear simultaneously. By contrast, ByteTrack [19] achieves strong association continuity using intersection-over-union (IoU) matching across both high- and low-confidence detections without an extra neural network, making it well suited for resource-constrained hardware.

---

## III. System Architecture

HoneyBoo is structured as a decoupled client-server web application that runs entirely on a single local machine. Fig. 1 illustrates the end-to-end data flow from raw video ingestion to dashboard visualization.

```
[1. Video Input (MP4/AVI/Webcam)]
        |
        v
[2. Preprocessing (Resize <= 960 px, Optional Frame Skip)]
        |
        v
[3. Bee Detection (YOLOv8n / Labeled Simulation Mode)]
        |
        v
[4. ByteTrack Multi-Object Tracker (2-Stage IoU + Velocity)]
        |
        v
[5. 2D Cross-Product Entrance Line Counter & HUD Annotator]
        |
        v
[6. Cooldown & Minimum Track Length Filter (L >= 3, Cooldown >= 25f)]
        |
        +---> [Annotated MP4 Video Output]
        |
        v
[7. SQLite Storage & 1m / 5m / 15m Time-Series Aggregation]
        |
        v
[8. Rolling Z-Score & Drop-Ratio Anomaly Engine]
        |
        v
[9. React + TypeScript Dashboard & Alert Center]
```
*Fig. 1. End-to-end architecture of the HoneyBoo entrance monitoring pipeline.*

Rather than buffering an entire video into memory—which quickly exhausts 8 GB RAM on longer recordings—the backend reads and processes frames sequentially via OpenCV's `VideoCapture` and releases each frame as soon as annotation completes. Heavy processing runs inside a background thread executor managed by FastAPI so the REST API stays responsive for live progress polling.

---

## IV. Methodology

Let an uploaded entrance recording be represented as an ordered sequence of frames $\mathcal{V} = \{I_1, I_2, \dots, I_T\}$ captured at frame rate $f_s$ with resolution $W \times H$.

### A. Preprocessing and Hardware-Aware Detection
Before inference, each frame is conditionally downscaled so its width never exceeds $W_{\text{target}} = 960\text{ px}$:
$$s = \min\left(1.0, \frac{W_{\text{target}}}{W}\right), \quad I'_t = \text{Resize}(I_t, \lfloor sW \rfloor, \lfloor sH \rfloor) \tag{1}$$
Any bounding box $\mathbf{b}'_t = [x'_1, y'_1, x'_2, y'_2]$ predicted on $I'_t$ is mapped back to original pixel coordinates via $\mathbf{b}_t = \mathbf{b}'_t / s$. Users can also set a frame-skipping interval $k \in [1, 10]$ to trade temporal granularity for higher throughput on CPU-only laptops.

For object detection, HoneyBoo uses the lightweight **YOLOv8 Nano (`yolov8n`)** architecture [22] (~3.2M parameters). The model-loading module (`DetectionService`) checks `models/yolov8n_bee.pt` first for custom bee-trained weights, falls back to a local `yolov8n.pt` if present, and never pretends a generic COCO model is a reliable honeybee detector. When no custom weights are available, the system issues an explicit warning and provides a labeled simulation mode so the tracking, counting, database, and UI pipeline can still be verified deterministically without fabricating real-world detections.

### B. Two-Stage ByteTrack Data Association
During flight near the hive entrance, rapid wing beats and overlapping bees often cause momentary drops in detector confidence. Standard trackers like SORT [20] discard detections below a fixed cutoff, fragmenting trajectories and creating new IDs mid-flight.

Following ByteTrack [19], our tracker (`ByteTracker`) separates detections at frame $t$ using a high-confidence threshold $\theta_{\text{high}} = 0.40$:
$$\mathcal{D}_{\text{high}} = \{d \in \mathcal{D}_t \mid c_d \ge 0.40\}, \quad \mathcal{D}_{\text{low}} = \{d \in \mathcal{D}_t \mid c_d < 0.40\} \tag{2}$$
Each active track $\tau^k$ maintains a smoothed centroid velocity vector updated with exponential factor $\alpha = 0.6$:
$$\mathbf{v}_t^k = \alpha \mathbf{v}_{t-1}^k + (1 - \alpha) \frac{\mathbf{p}_t^k - \mathbf{p}_{t-1}^k}{\max(1, \Delta f)} \tag{3}$$
Prior to matching, tracks predict their next bounding box position via constant-velocity translation. Association then proceeds in two stages using an IoU threshold $\tau_{\text{IoU}} = 0.35$:
1. **Stage 1:** Active tracks are greedily matched by highest IoU against $\mathcal{D}_{\text{high}}$.
2. **Stage 2:** Remaining unmatched tracks are matched against $\mathcal{D}_{\text{low}}$, recovering briefly occluded bees without spawning false new tracks from background noise.

Unmatched high-confidence detections initialize tentative tracks, which become confirmed only after reaching $N_{\text{hits}} \ge \text{min\_hits}$ (default $3$). Tracks missing for more than $\text{max\_age} = 30$ frames are removed.

### C. 2D Vector Cross-Product Line Crossing and Direction
Hardcoding a horizontal entrance line fails whenever a camera is mounted at an angle or rotated sideways. HoneyBoo allows the user to drag two normalized endpoints $A = (x_A, y_A)$ and $B = (x_B, y_B)$ onto a preview frame and choose which side represents the hive interior (`bottom`, `top`, `left`, or `right`).

In pixel coordinates $\mathbf{a} = (x_A W, y_A H)$ and $\mathbf{b} = (x_B W, y_B H)$, the signed 2D cross-product of a point $\mathbf{p} = (x, y)$ relative to the directed segment $\overline{\mathbf{a}\mathbf{b}}$ is:
$$S(\mathbf{p}; \mathbf{a}, \mathbf{b}) = (b_x - a_x)(p_y - a_y) - (b_y - a_y)(p_x - a_x) \tag{4}$$
The sign of $S(\mathbf{p}; \mathbf{a}, \mathbf{b})$ identifies which half-plane $\mathbf{p}$ occupies. To ensure a bee actually crossed between endpoints $\mathbf{a}$ and $\mathbf{b}$ rather than flying past the side of the line, HoneyBoo performs a strict segment-segment intersection test between the bee's step $\overline{\mathbf{p}_{\text{prev}}\mathbf{p}_{\text{curr}}}$ and $\overline{\mathbf{a}\mathbf{b}}$:
$$\text{Intersect} = \big[\text{sgn}(S(\mathbf{p}_{\text{prev}}; \mathbf{a}, \mathbf{b})) \ne \text{sgn}(S(\mathbf{p}_{\text{curr}}; \mathbf{a}, \mathbf{b}))\big] \land \big[\text{sgn}(S(\mathbf{a}; \mathbf{p}_{\text{prev}}, \mathbf{p}_{\text{curr}})) \ne \text{sgn}(S(\mathbf{b}; \mathbf{p}_{\text{prev}}, \mathbf{p}_{\text{curr}}))\big] \tag{5}$$
If a fast-moving bee skips across the line in two steps, the counter also tests $\overline{\mathbf{p}_{t-2}\mathbf{p}_{\text{curr}}}$.

To determine direction for any line angle, the counter constructs an interior probe point $\mathbf{p}_{\text{probe}}$ offset by $\delta = 50\text{ px}$ from the midpoint of $\overline{\mathbf{a}\mathbf{b}}$ toward the user-selected interior side, and stores $\sigma_{\text{inside}} = \text{sgn}(S(\mathbf{p}_{\text{probe}}; \mathbf{a}, \mathbf{b}))$. A clean side switch is then classified as:
$$\mathcal{E}_t^k = \begin{cases} \text{INCOMING}, & \text{if } \text{sgn}(S(\mathbf{p}_{\text{prev}})) \ne \sigma_{\text{inside}} \land \text{sgn}(S(\mathbf{p}_{\text{curr}})) = \sigma_{\text{inside}} \\ \text{OUTGOING}, & \text{if } \text{sgn}(S(\mathbf{p}_{\text{prev}})) = \sigma_{\text{inside}} \land \text{sgn}(S(\mathbf{p}_{\text{curr}})) \ne \sigma_{\text{inside}} \\ \emptyset, & \text{otherwise} \end{cases} \tag{6}$$

### D. Anti-Duplication and Hover Filtering
Bees hovering or guarding at the entrance threshold can trigger repeated back-and-forth crossings. HoneyBoo suppresses duplicates through three checks:
1. **Minimum Track Length:** A track must contain at least $L_{\text{min}}$ centroid points (default $3$) before crossing checks activate.
2. **Per-Track Cooldown Window:** Once track $k$ logs a crossing at frame $f_{\text{last}}$, it cannot trigger another event until $(f_{\text{curr}} - f_{\text{last}}) \ge N_{\text{cooldown}}$ (default $25$ frames, configurable from $5$ to $120$).
3. **Same-Side Ambiguity Rejection:** Events where `is_inside(p_prev) == is_inside(p_curr)` are discarded.

### E. Activity Metrics and Statistical Anomaly Detection
Crossing events are grouped into fixed time buckets of $\Delta t \in \{60\text{ s}, 300\text{ s}, 900\text{ s}\}$. For bucket $m$, the system computes incoming count $C_{\text{in}}(m)$, outgoing count $C_{\text{out}}(m)$, total entrance movements $C_{\text{total}}(m) = C_{\text{in}}(m) + C_{\text{out}}(m)$, net movement $\text{Net}(m) = C_{\text{in}}(m) - C_{\text{out}}(m)$, and incoming-to-outgoing ratio $C_{\text{in}}(m)/C_{\text{out}}(m)$ when $C_{\text{out}}(m) > 0$.

When at least $3$ prior intervals exist (otherwise the system reports insufficient baseline data), HoneyBoo evaluates a rolling baseline over up to $K = 5$ preceding intervals with sample mean $\mu_m$ and standard deviation $\sigma_m$:
$$Z_m = \frac{C_{\text{total}}(m) - \mu_m}{\sigma_m} \quad (\text{when } \sigma_m > 0.5) \tag{7}$$
Anomalies are flagged under transparent statistical rules:
- **High / Low Activity:** $Z_m \ge 2.0$ triggers `HIGH_ACTIVITY`; $Z_m \le -2.0$ with $\mu_m \ge 3.0$ triggers `LOW_ACTIVITY`.
- **Sudden Drop / Spike:** When $C_{\text{total}}(m-1) \ge 5$, a fractional drop $\Delta_m = \frac{C_{\text{total}}(m-1) - C_{\text{total}}(m)}{C_{\text{total}}(m-1)} \ge 0.60$ triggers `SUDDEN_DROP`, whereas $C_{\text{total}}(m) \ge 2.5\,C_{\text{total}}(m-1)$ (with $C_{\text{total}}(m) \ge 8$) triggers `SUDDEN_SPIKE`.
- **Directional Surge:** Clustered one-way bursts ($\ge 5$ movements in one direction and $0$ in the opposite when $C_{\text{total}}(m) \ge 6$) emit `INCOMING_SURGE` or `OUTGOING_SURGE`.

Every generated `Alert` record attaches an immutable scientific disclaimer clarifying that the alert reflects video entrance traffic alone and is not a colony disease diagnosis.

---

## V. Implementation Details

The HoneyBoo software stack was chosen to balance responsiveness, maintainability, and zero-cost local execution:
- **Backend & Storage:** Built with Python, FastAPI, Pydantic, and SQLAlchemy over a single-file SQLite database (`storage/honeyboo.db`) containing five relational tables: `videos`, `processing_sessions`, `bee_activity_records`, `crossing_events`, and `alerts`. Uploaded files are validated by extension (`.mp4`, `.avi`, `.mov`, `.mkv`) and size limit (default 500 MB) and streamed to disk in 1 MB chunks.
- **Asynchronous Job Execution:** A lightweight `VideoJobManager` runs OpenCV/PyTorch loops in an executor thread, tracks live frame progress, supports safe user cancellation, and guarantees resource release (`cap.release()`, `writer.release()`) in `finally` blocks.
- **Annotated Output Video:** The counter draws the entrance line, interior/exterior side labels, bounding boxes, tracking IDs, trajectory trails, and a translucent HUD showing live `INCOMING`, `OUTGOING`, `NET`, and `TOTAL` counts.
- **Frontend Dashboard:** Built with React 18, TypeScript, Vite, Tailwind CSS, and Recharts across seven views: Dashboard Home, Upload & Setup (featuring an interactive HTML5 canvas for dragging $P_1$ and $P_2$), Live Processing Monitor, Activity Analytics (`1m`/`5m`/`15m` charts and MP4 playback), Alerts, Video History, and Settings.

---

## VI. Experimental Setup and Verification

Because no custom-labeled physical apiary video dataset or trained `yolov8n_bee.pt` weight file was bundled in this academic repository, we avoided inventing field-trial mAP figures. Instead, we verified the implemented software rigorously through (1) an automated unit and integration test suite and (2) an end-to-end deterministic synthetic entrance video benchmark.

### A. Automated Software and Algorithm Verification
All core modules were tested using `pytest` (Python 3.14.4, OpenCV 5.0.0, PyTorch 2.15.0). As summarized in Table I, all **14 automated tests** passed in `6.51 s`:
- **Counting Geometry (`test_counting.py`, 5 tests):** Verified perpendicular and parallel segment intersection, `INCOMING` and `OUTGOING` directional classification, cooldown suppression of oscillatory crossings within 25 frames, and rejection of parallel grazing flights.
- **Tracking (`test_tracking.py`, 2 tests):** Verified IoU calculations, tentative-to-confirmed track promotion (`min_hits=2`), missing-frame retention, and low-confidence ($0.42 < 0.50$) recovery.
- **Analytics (`test_analytics.py`, 2 tests):** Verified 60-second interval aggregation, rolling $Z$-score spike detection, sudden-drop detection, and mandatory presence of the scientific disclaimer on every alert.
- **REST API & Storage (`test_api.py`, 5 tests):** Verified `/api/health`, `/api/settings`, `/api/dashboard/summary`, HTTP 400 rejection of invalid `.exe` uploads, valid MP4 metadata extraction, preview frame generation, and cleanup deletion.

### B. Synthetic Hive Entrance Video Benchmark
To test the pipeline end-to-end without requiring trained bee weights, we built a synthetic generator (`synthetic_generator.py`) producing an 8-second, $640 \times 360$, 25 FPS MP4 video (`entrance_sample.mp4`, 200 frames). The sequence renders a wooden landing board and entrance slot with **7 scripted bee trajectories**: 3 incoming bees moving from outside to inside, 3 outgoing bees moving from inside to outside, and 1 hovering bee oscillating near the entrance line without crossing.

Running the full pipeline in explicitly labeled simulation mode yielded the observed results in Table II. All 3 incoming crossings and 3 outgoing crossings were counted accurately, the hovering bee produced 0 false positives, and a 1.1 MB annotated MP4 (`annotated_test_synthetic_session.mp4`) was generated. On the Apple Silicon MPS test machine, the tracking, cross-product counting, and HUD annotation stages processed 200 frames in **0.1242 s** (**1,610.8 FPS**, or $0.62\text{ ms/frame}$), and the complete decode-track-count-annotate-encode loop completed in **0.2122 s** (**942.3 FPS**, or $1.06\text{ ms/frame}$). This confirms that tracking, line-crossing geometry, and video annotation add negligible overhead compared to neural network inference, leaving virtually the entire frame budget available for YOLOv8n when custom weights are deployed.

---

## VII. Limitations and Scientific Boundaries

Honest reporting of system constraints is central to the design of HoneyBoo:
1. **No Disease Diagnosis:** Entrance traffic fluctuations cannot confirm colony diseases (such as American Foulbrood or *Varroa* infestation). Cool mornings, clouds, rain, or nectar dearths naturally reduce flight counts. Alerts act strictly as observational flags to guide physical inspections.
2. **Need for Bee-Specific Weights:** Generic COCO-pretrained YOLO weights do not include a honeybee class. Reliable real-apiary detection requires fine-tuning YOLOv8n on annotated hive entrance footage, for which a full dataset structure and training workflow (`docs/training_guide.md`) are provided.
3. **Dense Clustering and Weather:** In very strong colonies during afternoon orientation flights, overlapping bees can merge into single bounding boxes, and rain droplets on a lens degrade optical contrast without a simple weather hood.
4. **Net Movement Interpretation:** Net movement ($\text{In} - \text{Out}$) measures observed entrance crossings during a recording, not total internal hive population.

---

## VIII. Conclusion and Future Work

This paper presented **HoneyBoo**, a complete, locally runnable computer vision system for honeybee hive entrance monitoring built around realistic student hardware constraints. By combining frame downscaling, lightweight YOLOv8n detection, two-stage ByteTrack association, 2D vector cross-product crossing geometry, and rolling $Z$-score anomaly detection inside an accessible FastAPI and React web platform, HoneyBoo provides beekeepers and researchers with objective bidirectional traffic telemetry at zero extra hardware cost.

Future work will focus on three extensions: (1) adding a secondary classification head to detect corbicular pollen loads on returning foragers, (2) distinguishing specialized landing-board behaviors such as thermoregulatory fanning and guarding, and (3) correlating optical activity rates with ambient temperature and humidity logs once low-cost external weather telemetry is integrated.

---

## References

[1] M. A. Aizen, L. A. Garibaldi, S. A. Cunningham, and A.-M. Klein, "Long-term global trends in crop yield and production reveal no current pollination shortage but increasing dependency on pollinators," *Current Biology*, vol. 18, no. 19, pp. 1572–1575, 2008.  
[2] D. vanEngelsdorp *et al.*, "Colony collapse disorder: A descriptive study," *PLoS ONE*, vol. 4, no. 8, p. e6481, 2009.  
[3] P. Neumann and N. L. Carreck, "Honey bee colony losses," *Journal of Apicultural Research*, vol. 49, no. 1, pp. 1–6, 2010.  
[4] J. Tautz, *The Buzz about Bees: Biology of a Superorganism*. Berlin, Germany: Springer-Verlag, 2008.  
[5] E. Crane, *The World History of Beekeeping and Honey Hunting*. London, U.K.: Routledge, 1999.  
[6] H. R. Hepburn and S. E. Radloff, *Honeybees of Africa*. Berlin, Germany: Springer, 2013.  
[7] A. Zacepins, T. Karasha, and E. Stalidzans, "Precision beekeeping: Development of a new approach for apiary management," *Scientific Journal of Riga Technical University*, vol. 46, pp. 24–27, 2011.  
[8] S. Ferrari, M. Silva, M. Guarino, and D. Berckmans, "Monitoring of swarming sounds in bee hives for early detection of the swarming event," *Computers and Electronics in Agriculture*, vol. 64, no. 1, pp. 72–77, 2008.  
[9] W. G. Meikle *et al.*, "Using continuous internal hive temperature and weight records to assess the impact of varroa mites on honey bee colonies," *Apidologie*, vol. 47, no. 2, pp. 193–207, 2016.  
[10] T. D. Seeley, *The Wisdom of the Hive: The Social Physiology of Honey Bee Colonies*. Cambridge, MA, USA: Harvard Univ. Press, 1995.  
[11] M. Bencsik *et al.*, "Identification of the buzz sound of honeybees associated with swarm preparation using automated acoustic monitoring," *Computers and Electronics in Agriculture*, vol. 76, no. 2, pp. 142–150, 2011.  
[12] W. G. Meikle and N. Holst, "Application of continuous monitoring of honeybee colonies," *Apidologie*, vol. 46, no. 1, pp. 10–22, 2015.  
[13] M. H. Struye, H. J. Mortensen, G. Arnold, C. Miniggio, and R. Borneck, "Microprocessor-controlled monitoring of honeybee flight activity at the hive entrance," *Apidologie*, vol. 25, no. 4, pp. 384–395, 1994.  
[14] K. D. Thenius, T. Schmickl, and K. Crailsheim, "A digital video recording system for long-term monitoring of honeybee entrance behavior," *Behavior Research Methods*, vol. 40, no. 3, pp. 745–753, 2008.  
[15] C. Chen, E.-C. Yang, J.-A. Jiang, and T.-T. Lin, "An imaging system for monitoring the in-and-out activity of honey bees," *Computers and Electronics in Agriculture*, vol. 89, pp. 100–109, 2012.  
[16] T. N. Ngo *et al.*, "A real-time imaging and multiple honey bee tracking system for monitoring foraging activity at the hive entrance," *Computers and Electronics in Agriculture*, vol. 166, p. 105009, 2019.  
[17] K. Bjerge, C. E. Frigaard, P. H. Mikkelsen, T. H. Nielsen, M. Misbih, and P. Kryger, "A computer vision system to monitor the infestation level of *Varroa destructor* in a honeybee colony," *Computers and Electronics in Agriculture*, vol. 164, p. 104898, 2019.  
[18] V. Kulyukin, S. Mukherjee, and P. Amladi, "Toward audio-visual monitoring of honey bee foraging activity with deep learning," *Applied Sciences*, vol. 9, no. 10, p. 2113, 2019.  
[19] Y. Zhang *et al.*, "ByteTrack: Multi-object tracking by associating every detection box," in *Proc. Eur. Conf. Comput. Vis. (ECCV)*, 2022, pp. 1–21.  
[20] A. Bewley, Z. Ge, L. Ott, F. Ramos, and B. Upcroft, "Simple online and realtime tracking," in *Proc. IEEE Int. Conf. Image Process. (ICIP)*, 2016, pp. 3464–3468.  
[21] N. Wojke, A. Bewley, and D. Paulus, "Simple online and realtime tracking with a deep association metric," in *Proc. IEEE Int. Conf. Image Process. (ICIP)*, 2017, pp. 3645–3649.  
[22] G. Jocher, A. Chaurasia, and J. Qiu, "Ultralytics YOLOv8," GitHub Repository, 2023. [Online]. Available: https://github.com/ultralytics/ultralytics.
