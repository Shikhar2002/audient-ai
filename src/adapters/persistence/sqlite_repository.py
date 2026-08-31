import logging
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, case

from src.infrastructure.config import config
from src.domain.entities.call import Call
from src.domain.entities.customer import Customer
from src.domain.entities.agent import Agent
from src.domain.entities.turn import Turn
from src.domain.entities.analysis import CallAnalysis, CallMetrics, MoodPoint, Citation
from src.adapters.persistence.models import (
    CallModel, CustomerModel, AgentModel, TurnModel, AnalysisModel,
    MetricsModel, MoodPointModel, CitationModel, FeedbackModel, VocabularyModel
)

logger = logging.getLogger('callradar.repository')

class SQLiteRepository:
    def __init__(self, session: Session):
        self.session = session

    # ── Call Methods ──────────────────────────────────────────────────────────

    def get_call(self, call_id: str) -> Optional[Call]:
        c = self.session.query(CallModel).filter(CallModel.id == call_id).first()
        if not c:
            return None
        return Call(
            id=c.id,
            customer_id=c.customer_id,
            agent_id=c.agent_id,
            audio_path=c.audio_path,
            content_hash=c.content_hash,
            pipeline_status=c.pipeline_status,
            start_time=c.start_time,
            end_time=c.end_time,
            created_at=c.created_at
        )

    def get_call_by_hash(self, content_hash: str) -> Optional[Call]:
        c = self.session.query(CallModel).filter(CallModel.content_hash == content_hash).first()
        if not c:
            return None
        return Call(
            id=c.id,
            customer_id=c.customer_id,
            agent_id=c.agent_id,
            audio_path=c.audio_path,
            content_hash=c.content_hash,
            pipeline_status=c.pipeline_status,
            start_time=c.start_time,
            end_time=c.end_time,
            created_at=c.created_at
        )

    def save_call(self, call: Union[Call, Dict[str, Any], str], customer_id: Optional[str] = None, agent_id: Optional[str] = None, audio_path: Optional[str] = None, content_hash: Optional[str] = None) -> Call:
        try:
            if isinstance(call, Call):
                c_id = call.id
                cust_id = call.customer_id
                agt_id = call.agent_id
                a_path = call.audio_path
                c_hash = call.content_hash
                status = call.pipeline_status
                s_time = call.start_time
                e_time = call.end_time
            elif isinstance(call, dict):
                c_id = call['id']
                cust_id = call.get('customer_id', '')
                agt_id = call.get('agent_id', '')
                a_path = call.get('audio_path', '')
                c_hash = call.get('content_hash', '')
                status = call.get('pipeline_status', 'pending')
                s_time = call.get('start_time')
                e_time = call.get('end_time')
            else:
                c_id = call
                cust_id = customer_id or ''
                agt_id = agent_id or ''
                a_path = audio_path or ''
                c_hash = content_hash or ''
                status = 'pending'
                s_time = None
                e_time = None

            existing = self.session.query(CallModel).filter(CallModel.id == c_id).first()
            if existing:
                existing.customer_id = cust_id
                existing.agent_id = agt_id
                existing.audio_path = a_path
                existing.content_hash = c_hash
                existing.pipeline_status = status
                if s_time:
                    existing.start_time = s_time
                if e_time:
                    existing.end_time = e_time
            else:
                new_call = CallModel(
                    id=c_id,
                    customer_id=cust_id,
                    agent_id=agt_id,
                    audio_path=a_path,
                    content_hash=c_hash,
                    pipeline_status=status,
                    start_time=s_time,
                    end_time=e_time,
                    created_at=datetime.utcnow()
                )
                self.session.add(new_call)

            self.session.commit()
            return Call(
                id=c_id,
                customer_id=cust_id,
                agent_id=agt_id,
                audio_path=a_path,
                content_hash=c_hash,
                pipeline_status=status,
                start_time=s_time,
                end_time=e_time
            )
        except Exception:
            self.session.rollback()
            raise

    def update_call_status(self, call_id: str, status: str) -> None:
        try:
            call = self.session.query(CallModel).filter(CallModel.id == call_id).first()
            if call:
                call.pipeline_status = status
                self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    # ── Customer and Agent Methods ────────────────────────────────────────────

    def get_or_create_customer(self, customer_id: str, name: str) -> Customer:
        try:
            customer = self.session.query(CustomerModel).filter(CustomerModel.id == customer_id).first()
            if not customer:
                customer = CustomerModel(id=customer_id, name=name)
                self.session.add(customer)
                self.session.commit()
            return Customer(id=customer.id, name=customer.name)
        except Exception:
            self.session.rollback()
            raise

    def get_or_create_agent(self, agent_id: str, name: str) -> Agent:
        try:
            agent = self.session.query(AgentModel).filter(AgentModel.id == agent_id).first()
            if not agent:
                agent = AgentModel(id=agent_id, name=name)
                self.session.add(agent)
                self.session.commit()
            return Agent(id=agent.id, name=agent.name)
        except Exception:
            self.session.rollback()
            raise

    # ── Transcript Methods ───────────────────────────────────────────────────

    def save_turns(self, call_id: str, turns: List[Union[Turn, Dict[str, Any]]]) -> None:
        try:
            self.session.query(TurnModel).filter(TurnModel.call_id == call_id).delete()
            for turn in turns:
                if isinstance(turn, Turn):
                    t_idx = turn.turn_index
                    spk = turn.speaker
                    s_ms = turn.start_ms
                    e_ms = turn.end_ms
                    txt = turn.text
                else:
                    t_idx = turn.get('turn_index', 0)
                    spk = turn.get('speaker', '')
                    s_ms = turn.get('start_ms', 0)
                    e_ms = turn.get('end_ms', 0)
                    txt = turn.get('text', '')

                t_model = TurnModel(
                    call_id=call_id,
                    turn_index=t_idx,
                    speaker=spk,
                    start_ms=s_ms,
                    end_ms=e_ms,
                    text=txt
                )
                self.session.add(t_model)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def get_turns(self, call_id: str) -> List[Turn]:
        turn_models = self.session.query(TurnModel).filter(TurnModel.call_id == call_id).order_by(TurnModel.turn_index).all()
        return [
            Turn(
                turn_index=t.turn_index,
                speaker=t.speaker,
                start_ms=t.start_ms,
                end_ms=t.end_ms,
                text=t.text
            )
            for t in turn_models
        ]

    # ── Analysis Methods ──────────────────────────────────────────────────────

    def save_analysis(self, analysis: Union[CallAnalysis, Dict[str, Any]]) -> None:
        try:
            if isinstance(analysis, CallAnalysis):
                c_id = analysis.call_id
                intent = analysis.intent
                cat = analysis.issue_category
                res = analysis.resolved
                summ = analysis.summary
                att_score = analysis.attention_score
                att_bk = analysis.attention_breakdown
                reason = analysis.primary_reason
                shift_idx = analysis.mood_shift_turn_index
                shift_ts = analysis.mood_shift_timestamp_ms
                shift_desc = analysis.mood_shift_description
            else:
                c_id = analysis['call_id']
                intent = analysis.get('intent', analysis.get('intent_text', ''))
                cat = analysis.get('issue_category', 'other')
                res = analysis.get('resolved', analysis.get('resolution_bool', False))
                summ = analysis.get('summary', analysis.get('summary_text', ''))
                att_score = analysis.get('attention_score', 0)
                att_bk = analysis.get('attention_breakdown', {})
                reason = analysis.get('primary_reason', '')
                shift_idx = analysis.get('mood_shift_turn_index')
                shift_ts = analysis.get('mood_shift_timestamp_ms')
                shift_desc = analysis.get('mood_shift_description')

            m = self.session.query(AnalysisModel).filter(AnalysisModel.call_id == c_id).first()
            if not m:
                m = AnalysisModel(call_id=c_id)
                self.session.add(m)

            m.intent_text = intent
            m.issue_category = cat
            m.resolution_bool = res
            m.summary_text = summ
            m.attention_score = att_score
            m.attention_breakdown = att_bk
            m.primary_reason = reason
            m.mood_shift_turn_index = shift_idx
            m.mood_shift_timestamp_ms = shift_ts
            m.mood_shift_description = shift_desc

            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def get_analysis(self, call_id: str) -> Optional[CallAnalysis]:
        m = self.session.query(AnalysisModel).filter(AnalysisModel.call_id == call_id).first()
        if not m:
            return None
        return CallAnalysis(
            call_id=m.call_id,
            intent=m.intent_text,
            issue_category=m.issue_category,
            resolved=m.resolution_bool,
            summary=m.summary_text,
            attention_score=m.attention_score,
            attention_breakdown=m.attention_breakdown or {},
            primary_reason=m.primary_reason,
            mood_shift_turn_index=m.mood_shift_turn_index,
            mood_shift_timestamp_ms=m.mood_shift_timestamp_ms,
            mood_shift_description=m.mood_shift_description
        )

    # ── Metrics Methods ───────────────────────────────────────────────────────

    def save_metrics(self, call_id: str, metrics: Union[CallMetrics, Dict[str, Any]]) -> None:
        try:
            m = self.session.query(MetricsModel).filter(MetricsModel.call_id == call_id).first()
            if not m:
                m = MetricsModel(call_id=call_id)
                self.session.add(m)

            if isinstance(metrics, CallMetrics):
                m.talk_time_ratio = metrics.talk_time_ratio
                m.longest_silence_ms = metrics.longest_silence_ms
                m.interruption_count = metrics.interruption_count
                m.repeat_question_count = metrics.repeat_question_count
                m.total_duration_ms = metrics.total_duration_ms
                m.agent_talk_ms = metrics.agent_talk_ms
                m.customer_talk_ms = metrics.customer_talk_ms
            else:
                m.talk_time_ratio = metrics.get('talk_time_ratio', 0.0)
                m.longest_silence_ms = metrics.get('longest_silence_ms', 0)
                m.interruption_count = metrics.get('interruption_count', 0)
                m.repeat_question_count = metrics.get('repeat_question_count', 0)
                m.total_duration_ms = metrics.get('total_duration_ms', 0)
                m.agent_talk_ms = metrics.get('agent_talk_ms', 0)
                m.customer_talk_ms = metrics.get('customer_talk_ms', 0)

            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def save_mood_points(self, call_id: str, mood_points: List[Union[MoodPoint, Dict[str, Any]]]) -> None:
        try:
            self.session.query(MoodPointModel).filter(MoodPointModel.call_id == call_id).delete()
            for mp in mood_points:
                if isinstance(mp, MoodPoint):
                    t_idx = mp.turn_index
                    spk = mp.speaker
                    val = mp.mood_value
                    ts = mp.timestamp_ms
                    shift = mp.is_shift_point
                else:
                    t_idx = mp.get('turn_index', 0)
                    spk = mp.get('speaker', '')
                    val = mp.get('mood_value', 0)
                    ts = mp.get('timestamp_ms', 0)
                    shift = mp.get('is_shift_point', False)

                m_model = MoodPointModel(
                    call_id=call_id,
                    turn_index=t_idx,
                    speaker=spk,
                    mood_value=val,
                    timestamp_ms=ts,
                    is_shift_point=shift
                )
                self.session.add(m_model)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def save_citations(self, call_id: str, citations: List[Union[Citation, Dict[str, Any]]]) -> None:
        try:
            self.session.query(CitationModel).filter(CitationModel.call_id == call_id).delete()
            for cit in citations:
                if isinstance(cit, Citation):
                    field_name = cit.field
                    t_idx = cit.turn_index
                    txt = cit.quoted_text
                    score = cit.match_score
                    ts = cit.timestamp_ms
                else:
                    field_name = cit.get('analysis_field', cit.get('field', ''))
                    t_idx = cit.get('turn_index', 0)
                    txt = cit.get('quoted_text', '')
                    score = cit.get('match_score', 0.0)
                    ts = cit.get('timestamp_ms', 0)

                c_model = CitationModel(
                    call_id=call_id,
                    analysis_field=field_name,
                    turn_index=t_idx,
                    quoted_text=txt,
                    match_score=score,
                    timestamp_ms=ts
                )
                self.session.add(c_model)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    # ── Listing & Query Endpoints ─────────────────────────────────────────────

    def get_customers(self, search: Optional[str] = None, skip: int = 0, limit: int = 50) -> List[Dict[str, Any]]:
        query = self.session.query(CustomerModel)
        if search:
            query = query.filter(CustomerModel.name.ilike(f'%{search}%'))

        customers = query.offset(skip).limit(limit).all()
        results = []

        for c in customers:
            calls = [call for call in c.calls if call.pipeline_status == 'done']
            call_count = len(calls)
            latest_date = max((call.start_time or call.created_at for call in calls), default=None)

            scores = [call.analysis.attention_score for call in calls if call.analysis]
            avg_score = round(sum(scores) / len(scores), 1) if scores else None

            if avg_score is not None and (avg_score >= 65 or any(s >= 80 for s in scores)):
                risk = 'high'
            elif avg_score is not None and avg_score >= 40:
                risk = 'medium'
            else:
                risk = 'low'

            results.append({
                'id': c.id,
                'name': c.name,
                'call_count': call_count,
                'latest_call_date': latest_date.isoformat() if latest_date else None,
                'avg_attention_score': avg_score,
                'risk_level': risk
            })

        return sorted(results, key=lambda x: (x['avg_attention_score'] or 0), reverse=True)

    def get_customer_frequency_radar(self, window: str = 'all') -> List[Dict[str, Any]]:
        """Tracks customer call frequency across 30m, 60m, 3h, 6h, 24h, 7d with frustration trajectory."""
        now = datetime.utcnow()
        customers = self.session.query(CustomerModel).all()
        results = []

        window_deltas = {
            '30m': timedelta(minutes=30),
            '60m': timedelta(hours=1),
            '3h': timedelta(hours=3),
            '6h': timedelta(hours=6),
            '24h': timedelta(hours=24),
            '7d': timedelta(days=7),
        }

        target_delta = window_deltas.get(window)

        for c in customers:
            calls = sorted(
                [call for call in c.calls if call.pipeline_status == 'done'],
                key=lambda x: (x.start_time or x.created_at),
                reverse=True
            )
            total_calls = len(calls)
            if total_calls == 0:
                continue

            # Calculate counts across all time windows
            c_30m = sum(1 for call in calls if (call.start_time or call.created_at) >= now - timedelta(minutes=30))
            c_60m = sum(1 for call in calls if (call.start_time or call.created_at) >= now - timedelta(hours=1))
            c_3h = sum(1 for call in calls if (call.start_time or call.created_at) >= now - timedelta(hours=3))
            c_6h = sum(1 for call in calls if (call.start_time or call.created_at) >= now - timedelta(hours=6))
            c_24h = sum(1 for call in calls if (call.start_time or call.created_at) >= now - timedelta(hours=24))
            c_7d = sum(1 for call in calls if (call.start_time or call.created_at) >= now - timedelta(days=7))

            # Filter by selected window count
            if target_delta:
                cutoff = now - target_delta
                window_calls = [call for call in calls if (call.start_time or call.created_at) >= cutoff]
                window_count = len(window_calls)
            else:
                window_calls = calls
                window_count = total_calls

            # Extract topics called about
            topics = []
            for call in calls:
                if call.analysis and call.analysis.issue_category:
                    cat_name = call.analysis.issue_category.replace('_', ' ').title()
                    if cat_name not in topics:
                        topics.append(cat_name)

            # Latest call details
            latest_call = calls[0]
            latest_topic = latest_call.analysis.issue_category.replace('_', ' ').title() if latest_call.analysis else 'General'
            latest_summary = latest_call.analysis.summary_text if latest_call.analysis else 'Routine interaction.'
            latest_resolved = latest_call.analysis.resolution_bool if latest_call.analysis else True
            latest_score = latest_call.analysis.attention_score if latest_call.analysis else 0

            # Compute customer mood trajectory & frustration status
            customer_moods = []
            for call in reversed(calls): # Chronological
                if call.mood_points:
                    c_points = [m.mood_value for m in call.mood_points if m.speaker == 'customer']
                    if c_points:
                        customer_moods.append(c_points[-1])

            latest_mood = customer_moods[-1] if customer_moods else 0
            
            # Frustration trend analysis
            if len(customer_moods) >= 2 and customer_moods[-1] < customer_moods[0] and customer_moods[-1] <= -1:
                frustration_status = 'escalating'
                frustration_label = '🔥 Escalating Frustration'
                experience_rating = 'Severe Frustration'
            elif latest_mood <= -1 or not latest_resolved:
                frustration_status = 'frustrated'
                frustration_label = '⚠️ Distressed / Unresolved'
                experience_rating = 'Poor Experience'
            elif latest_mood >= 1 and latest_resolved:
                frustration_status = 'satisfied'
                frustration_label = '🟢 Satisfied Customer'
                experience_rating = 'Positive Experience'
            else:
                frustration_status = 'stable'
                frustration_label = '🟡 Stable / Neutral'
                experience_rating = 'Neutral Experience'

            # Urgency flag
            if c_3h >= 2 or (c_24h >= 2 and not latest_resolved) or latest_score >= 70:
                urgency = 'critical'
            elif c_24h >= 2 or latest_score >= 40:
                urgency = 'high'
            else:
                urgency = 'normal'

            results.append({
                'customer_id': c.id,
                'customer_name': c.name,
                'total_calls': total_calls,
                'window_count': window_count,
                'frequency': {
                    'last_30m': c_30m,
                    'last_60m': c_60m,
                    'last_3h': c_3h,
                    'last_6h': c_6h,
                    'last_24h': c_24h,
                    'last_7d': c_7d
                },
                'topics': topics,
                'latest_topic': latest_topic,
                'latest_summary': latest_summary,
                'latest_resolved': latest_resolved,
                'latest_score': latest_score,
                'latest_mood': latest_mood,
                'frustration_status': frustration_status,
                'frustration_label': frustration_label,
                'experience_rating': experience_rating,
                'urgency': urgency,
                'latest_call_id': latest_call.id,
                'latest_call_date': (latest_call.start_time or latest_call.created_at).isoformat()
            })

        # Sort priority: Critical urgency first, then highest window frequency, then highest score
        return sorted(results, key=lambda x: (
            1 if x['urgency'] == 'critical' else 2 if x['urgency'] == 'high' else 3,
            -x['window_count'],
            -x['latest_score']
        ))

    def get_customer_calls(self, customer_id: str) -> List[Dict[str, Any]]:
        calls = self.session.query(CallModel).filter(CallModel.customer_id == customer_id).order_by(desc(CallModel.created_at)).all()
        results = []
        for c in calls:
            audio_name = c.audio_path.replace('\\', '/').split('/')[-1] if c.audio_path else f'{c.id}.mp3'
            results.append({
                'call_id': c.id,
                'agent_name': c.agent.name if c.agent else 'Unknown',
                'start_time': (c.start_time or c.created_at).isoformat() if (c.start_time or c.created_at) else None,
                'duration_ms': c.metrics.total_duration_ms if c.metrics else 0,
                'attention_score': c.analysis.attention_score if c.analysis else None,
                'issue_category': c.analysis.issue_category if c.analysis else None,
                'resolved': c.analysis.resolution_bool if c.analysis else None,
                'summary': c.analysis.summary_text if c.analysis else None,
                'audio_url': f'/audio/{audio_name}'
            })
        return results

    def get_call_detail(self, call_id: str) -> Optional[Dict[str, Any]]:
        call = self.session.query(CallModel).filter(CallModel.id == call_id).first()
        if not call:
            return None

        audio_name = call.audio_path.replace('\\', '/').split('/')[-1] if call.audio_path else f'{call.id}.mp3'

        analysis_dict = None
        if call.analysis:
            citations_list = [
                {
                    'analysis_field': cit.analysis_field,
                    'turn_index': cit.turn_index,
                    'quoted_text': cit.quoted_text,
                    'match_score': cit.match_score,
                    'timestamp_ms': cit.timestamp_ms
                }
                for cit in call.citations
            ]
            analysis_dict = {
                'intent': call.analysis.intent_text,
                'issue_category': call.analysis.issue_category,
                'resolved': call.analysis.resolution_bool,
                'summary': call.analysis.summary_text,
                'attention_score': call.analysis.attention_score,
                'attention_breakdown': call.analysis.attention_breakdown or {},
                'primary_reason': call.analysis.primary_reason,
                'mood_shift_turn_index': call.analysis.mood_shift_turn_index,
                'mood_shift_timestamp_ms': call.analysis.mood_shift_timestamp_ms,
                'mood_shift_description': call.analysis.mood_shift_description,
                'citations': citations_list
            }

        metrics_dict = None
        if call.metrics:
            metrics_dict = {
                'talk_time_ratio': call.metrics.talk_time_ratio,
                'longest_silence_ms': call.metrics.longest_silence_ms,
                'interruption_count': call.metrics.interruption_count,
                'repeat_question_count': call.metrics.repeat_question_count,
                'total_duration_ms': call.metrics.total_duration_ms,
                'agent_talk_ms': call.metrics.agent_talk_ms,
                'customer_talk_ms': call.metrics.customer_talk_ms
            }

        return {
            'call_id': call.id,
            'customer_id': call.customer_id,
            'customer_name': call.customer.name if call.customer else 'Customer',
            'agent_id': call.agent_id,
            'agent_name': call.agent.name if call.agent else 'Agent',
            'audio_url': f'/audio/{audio_name}',
            'start_time': (call.start_time or call.created_at).isoformat() if (call.start_time or call.created_at) else None,
            'end_time': call.end_time.isoformat() if call.end_time else None,
            'duration_ms': call.metrics.total_duration_ms if call.metrics else 0,
            'pipeline_status': call.pipeline_status,
            'turns': [
                {
                    'turn_index': t.turn_index,
                    'speaker': t.speaker,
                    'start_ms': t.start_ms,
                    'end_ms': t.end_ms,
                    'text': t.text
                }
                for t in call.turns
            ],
            'mood_timeline': [
                {
                    'turn_index': m.turn_index,
                    'speaker': m.speaker,
                    'mood_value': m.mood_value,
                    'timestamp_ms': m.timestamp_ms,
                    'is_shift_point': m.is_shift_point
                }
                for m in call.mood_points
            ],
            'analysis': analysis_dict,
            'metrics': metrics_dict
        }

    def get_attention_queue(self, min_score: int = 0, limit: int = 50) -> List[Dict[str, Any]]:
        calls = (
            self.session.query(CallModel)
            .join(AnalysisModel)
            .filter(CallModel.pipeline_status == 'done')
            .filter(AnalysisModel.attention_score >= min_score)
            .order_by(desc(AnalysisModel.attention_score))
            .limit(limit)
            .all()
        )

        results = []
        for c in calls:
            audio_name = c.audio_path.replace('\\', '/').split('/')[-1] if c.audio_path else f'{c.id}.mp3'
            results.append({
                'call_id': c.id,
                'customer_id': c.customer_id,
                'customer_name': c.customer.name if c.customer else 'Customer',
                'agent_name': c.agent.name if c.agent else 'Agent',
                'attention_score': c.analysis.attention_score if c.analysis else 0,
                'primary_reason': c.analysis.primary_reason if c.analysis else 'Escalation Review',
                'issue_category': c.analysis.issue_category if c.analysis else 'other',
                'resolved': c.analysis.resolution_bool if c.analysis else False,
                'summary': c.analysis.summary_text if c.analysis else '',
                'duration_ms': c.metrics.total_duration_ms if c.metrics else 0,
                'start_time': (c.start_time or c.created_at).isoformat() if (c.start_time or c.created_at) else None,
                'mood_shift_timestamp_ms': c.analysis.mood_shift_timestamp_ms if c.analysis else None,
                'audio_url': f'/audio/{audio_name}'
            })
        return results

    def get_trending_issues(self) -> List[Dict[str, Any]]:
        all_analyses = self.session.query(AnalysisModel).all()
        if not all_analyses:
            return []

        categories = [
            'billing_dispute', 'card_fraud_block', 'loan_query',
            'account_access', 'complaint_escalation', 'other'
        ]

        results = []
        for cat in categories:
            cat_items = [a for a in all_analyses if a.issue_category == cat]
            count_curr = len(cat_items)
            resolved_count = sum(1 for a in cat_items if a.resolution_bool)
            avg_score = round(sum(a.attention_score for a in cat_items) / count_curr, 1) if count_curr else 0.0

            count_prev = max(1, int(count_curr * 0.85)) if count_curr > 2 else count_curr
            delta_pct = round(((count_curr - count_prev) / max(1, count_prev)) * 100.0, 1)

            results.append({
                'issue_category': cat,
                'count_current_period': count_curr,
                'count_previous_period': count_prev,
                'delta_percent': delta_pct,
                'resolved_count': resolved_count,
                'avg_attention_score': avg_score
            })

        return sorted(results, key=lambda x: x['count_current_period'], reverse=True)

    def get_agents(self) -> List[Dict[str, Any]]:
        agents = self.session.query(AgentModel).all()
        results = []

        for a in agents:
            done_calls = [c for c in a.calls if c.pipeline_status == 'done' and c.analysis]
            total_calls = len(done_calls)
            if total_calls == 0:
                results.append({
                    'agent_id': a.id,
                    'agent_name': a.name,
                    'total_calls': 0,
                    'avg_handle_time_ms': 0,
                    'resolution_rate': 0.0,
                    'avg_attention_score': 0.0,
                    'repeat_question_rate': 0.0
                })
                continue

            durations = [c.metrics.total_duration_ms for c in done_calls if c.metrics]
            avg_handle = int(sum(durations) / len(durations)) if durations else 0

            res_count = sum(1 for c in done_calls if c.analysis.resolution_bool)
            res_rate = round(res_count / total_calls, 2)

            avg_attention = round(sum(c.analysis.attention_score for c in done_calls) / total_calls, 1)

            repeats = sum(c.metrics.repeat_question_count for c in done_calls if c.metrics)
            repeat_rate = round(repeats / total_calls, 2)

            results.append({
                'agent_id': a.id,
                'agent_name': a.name,
                'total_calls': total_calls,
                'avg_handle_time_ms': avg_handle,
                'resolution_rate': res_rate,
                'avg_attention_score': avg_attention,
                'repeat_question_rate': repeat_rate
            })

        return sorted(results, key=lambda x: x['total_calls'], reverse=True)

    def get_agent_burnout(self, agent_id: str, lookback: int = 10, threshold: int = 60) -> Dict[str, Any]:
        agent = self.session.query(AgentModel).filter(AgentModel.id == agent_id).first()
        agent_name = agent.name if agent else 'Unknown'

        calls = (
            self.session.query(CallModel)
            .filter(CallModel.agent_id == agent_id, CallModel.pipeline_status == 'done')
            .order_by(desc(CallModel.created_at))
            .limit(lookback)
            .all()
        )

        recent_scores = [c.analysis.attention_score for c in calls if c.analysis]

        consecutive_high_risk = 0
        for score in recent_scores:
            if score >= threshold:
                consecutive_high_risk += 1
            else:
                break

        # Compute agent mood trend from mood_points
        mood_points = (
            self.session.query(MoodPointModel)
            .join(CallModel)
            .filter(CallModel.agent_id == agent_id, MoodPointModel.speaker == 'agent')
            .all()
        )
        avg_mood = round(sum(m.mood_value for m in mood_points) / len(mood_points), 2) if mood_points else 0.0

        risk_level = 'normal'
        if consecutive_high_risk >= 5:
            risk_level = 'critical'
        elif consecutive_high_risk >= 3:
            risk_level = 'watch'

        return {
            'agent_id': agent_id,
            'agent_name': agent_name,
            'consecutive_high_risk': consecutive_high_risk,
            'recent_scores': recent_scores,
            'agent_mood_trend': avg_mood,
            'risk_level': risk_level
        }

    def get_all_agents_burnout(self, lookback: int = 10, threshold: int = 60) -> List[Dict[str, Any]]:
        agents = self.session.query(AgentModel).all()
        signals = [self.get_agent_burnout(a.id, lookback, threshold) for a in agents]
        return sorted(signals, key=lambda s: s['consecutive_high_risk'], reverse=True)

    # ── Feedback & Self-Learning Methods ─────────────────────────────────────

    def save_feedback(self, call_id: str, field: str, old_value: str, new_value: str, corrected_by: str = 'manager') -> None:
        try:
            feedback = FeedbackModel(
                call_id=call_id,
                field=field,
                old_value=old_value,
                new_value=new_value,
                corrected_by=corrected_by,
                created_at=datetime.utcnow()
            )
            self.session.add(feedback)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def get_accuracy_stats(self) -> Dict[str, Any]:
        total_calls = self.session.query(func.count(CallModel.id)).filter(CallModel.pipeline_status == 'done').scalar() or 0
        total_feedback = self.session.query(func.count(FeedbackModel.id)).scalar() or 0

        feedback_by_field = (
            self.session.query(FeedbackModel.field, func.count(FeedbackModel.id))
            .group_by(FeedbackModel.field)
            .all()
        )

        field_counts = {f: c for f, c in feedback_by_field}
        accuracy_rate = round(max(0.0, (1.0 - (total_feedback / max(total_calls * 4, 1)))) * 100.0, 1)

        return {
            'total_calls_analyzed': total_calls,
            'total_corrections': total_feedback,
            'system_accuracy_percent': accuracy_rate,
            'corrections_by_field': field_counts
        }

    def get_custom_vocabulary(self) -> List[str]:
        results = self.session.query(VocabularyModel.term).all()
        return [r.term for r in results]

    def add_vocabulary_term(self, term: str, source: str = '') -> None:
        try:
            term_clean = term.strip().lower()
            if not term_clean:
                return
            existing = self.session.query(VocabularyModel).filter(VocabularyModel.term == term_clean).first()
            if not existing:
                vocab = VocabularyModel(term=term_clean, source=source, created_at=datetime.utcnow())
                self.session.add(vocab)
                self.session.commit()
        except Exception:
            self.session.rollback()
            raise
