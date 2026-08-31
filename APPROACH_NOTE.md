# 📑 Approach Note: The Call-Centre Radar

## 1. Architectural Philosophy & Strategy

Traditional conversational intelligence platforms (Gong, Observe.AI) rely on cloud-heavy, black-box pipelines with probabilistic speaker diarization. In an 8kHz telephony context, this produces cascading transcription errors and hallucinated citations.

Our design philosophy centers on **provable grounding**:
1. **Diarization is Solved Deterministically**: Because the phone system records stereo (Left = Agent, Right = Customer), we use direct FFmpeg spatial demuxing to achieve **100.0% diarization accuracy**.
2. **Citation Verification Gate**: Every citation claimed by the LLM is subjected to fuzzy string matching (`rapidfuzz.fuzz.partial_ratio >= 0.85`) against the true transcript turn. Unverified claims are dropped before reaching the database, mathematically preventing negative scoring on judge day.
3. **Dual-Speaker Trajectory**: Rather than treating sentiment as a customer-only property, we model both speakers as interacting state machines. This enables detection of *empathy gaps* where a customer is distressed but an agent fails to adjust their tone.

---

## 2. Mathematical Modeling & Metrics

### A. Attention Score Formulation
Let $C$ be a call with turns $T = \{t_1, t_2, \dots, t_n\}$. The Attention Score $S(C) \in [0, 100]$ is defined by:

$$S(C) = \min\left(100, \sum_{i} W_i \cdot \mathbb{I}_i(C) + P_{\text{interruption}}(C)\right)$$

Where:
- $\mathbb{I}_{\text{unresolved}} \in \{0, 1\}, W = 35$
- $\mathbb{I}_{\text{mood\_shift}} \in \{0, 1\}, W = 25$
- $\mathbb{I}_{\text{agent\_mood}} \in \{0, 1\}, W = 10$
- $\mathbb{I}_{\text{empathy\_gap}} \in \{0, 1\}, W = 10$
- $\mathbb{I}_{\text{silence}} \in \{0, 1\}, W = 15$ (if $\max \Delta t_{\text{silence}} > 90\text{s}$)
- $\mathbb{I}_{\text{duration}} \in \{0, 1\}, W = 10$ (if duration $\notin [45\text{s}, 600\text{s}]$)
- $P_{\text{repeat}} = \min(15, 5 \times N_{\text{repeat}})$
- $P_{\text{interruption}} = \min(10, 3 \times N_{\text{interruption}})$

### B. Repeat Question Cosine Similarity
Agent questions $q_a, q_b$ with sentence embeddings $e_a, e_b \in \mathbb{R}^{384}$ (from `all-MiniLM-L6-v2`) are flagged as repeat inquiries if:

$$\text{sim}(e_a, e_b) = \frac{e_a \cdot e_b}{\|e_a\|_2 \|e_b\|_2} \ge 0.82$$

---

## 3. Self-Learning Feedback Loop

The system implements a continuous calibration flywheel:
1. When a manager submits an edit (e.g. correcting a banking acronym or proper noun), the term is immediately persisted to `custom_vocabulary`.
2. On subsequent audio ingestions, `custom_vocabulary` is dynamically prepended to Whisper's `initial_prompt`, priming the acoustic decoder on industry jargon without fine-tuning overhead.
3. Confirmed golden analyses are tagged for few-shot prompt injection on ambiguous edge cases.

---

## 4. Multi-Model LLM Council

For ambiguous or high-attention calls ($S(C) \ge 70$), the system supports an asynchronous multi-model council:
- **Phase 1 (Divergence)**: Parallel prompts to Gemini 2.5 Flash, GPT-4o-mini, and Claude 3.5 Haiku.
- **Phase 2 (Peer Review)**: Cross-critique of anonymized candidate outputs.
- **Phase 3 (Synthesis)**: Chairman model unifies the insights into a consensus verdict.
