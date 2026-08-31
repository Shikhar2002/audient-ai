from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text, JSON, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from src.infrastructure.database import Base

class CustomerModel(Base):
    __tablename__ = 'customers'
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    calls = relationship('CallModel', back_populates='customer')

class AgentModel(Base):
    __tablename__ = 'agents'
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    calls = relationship('CallModel', back_populates='agent')

class CallModel(Base):
    __tablename__ = 'calls'
    id = Column(String, primary_key=True)
    customer_id = Column(String, ForeignKey('customers.id'), nullable=False)
    agent_id = Column(String, ForeignKey('agents.id'), nullable=False)
    audio_path = Column(String, nullable=False)
    content_hash = Column(String, nullable=False, index=True)
    pipeline_status = Column(String, default='pending')
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    customer = relationship('CustomerModel', back_populates='calls')
    agent = relationship('AgentModel', back_populates='calls')
    turns = relationship('TurnModel', back_populates='call', order_by='TurnModel.turn_index', cascade='all, delete-orphan')
    analysis = relationship('AnalysisModel', back_populates='call', uselist=False, cascade='all, delete-orphan')
    metrics = relationship('MetricsModel', back_populates='call', uselist=False, cascade='all, delete-orphan')
    mood_points = relationship('MoodPointModel', back_populates='call', cascade='all, delete-orphan')
    citations = relationship('CitationModel', back_populates='call', cascade='all, delete-orphan')

class TurnModel(Base):
    __tablename__ = 'transcript_turns'
    id = Column(Integer, primary_key=True, autoincrement=True)
    call_id = Column(String, ForeignKey('calls.id'), nullable=False)
    turn_index = Column(Integer, nullable=False)
    speaker = Column(String, nullable=False)
    start_ms = Column(Integer, nullable=False)
    end_ms = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    
    call = relationship('CallModel', back_populates='turns')
    __table_args__ = (Index('idx_turns_call_index', 'call_id', 'turn_index'),)

class AnalysisModel(Base):
    __tablename__ = 'analysis'
    call_id = Column(String, ForeignKey('calls.id'), primary_key=True)
    intent_text = Column(String, nullable=False, default='')
    issue_category = Column(String, nullable=False, default='other')
    resolution_bool = Column(Boolean, nullable=False, default=False)
    summary_text = Column(String(300), nullable=False, default='')
    attention_score = Column(Integer, nullable=False, default=0)
    attention_breakdown = Column(JSON, nullable=False, default=dict)
    primary_reason = Column(String, default='')
    mood_shift_turn_index = Column(Integer, nullable=True)
    mood_shift_timestamp_ms = Column(Integer, nullable=True)
    mood_shift_description = Column(String, nullable=True)
    
    call = relationship('CallModel', back_populates='analysis')

class MetricsModel(Base):
    __tablename__ = 'call_metrics'
    call_id = Column(String, ForeignKey('calls.id'), primary_key=True)
    talk_time_ratio = Column(Float, default=0.0)
    longest_silence_ms = Column(Integer, default=0)
    interruption_count = Column(Integer, default=0)
    repeat_question_count = Column(Integer, default=0)
    total_duration_ms = Column(Integer, default=0)
    agent_talk_ms = Column(Integer, default=0)
    customer_talk_ms = Column(Integer, default=0)
    
    call = relationship('CallModel', back_populates='metrics')

class MoodPointModel(Base):
    __tablename__ = 'mood_points'
    id = Column(Integer, primary_key=True, autoincrement=True)
    call_id = Column(String, ForeignKey('calls.id'), nullable=False)
    turn_index = Column(Integer, nullable=False)
    speaker = Column(String, nullable=False)  # 'agent' | 'customer' — DUAL
    mood_value = Column(Integer, nullable=False)
    timestamp_ms = Column(Integer, default=0)
    is_shift_point = Column(Boolean, default=False)
    
    call = relationship('CallModel', back_populates='mood_points')

class CitationModel(Base):
    __tablename__ = 'citations'
    id = Column(Integer, primary_key=True, autoincrement=True)
    call_id = Column(String, ForeignKey('calls.id'), nullable=False)
    analysis_field = Column(String, nullable=False)
    turn_index = Column(Integer, nullable=False)
    quoted_text = Column(Text, nullable=False)
    match_score = Column(Float, default=0.0)
    timestamp_ms = Column(Integer, default=0)
    
    call = relationship('CallModel', back_populates='citations')

class FeedbackModel(Base):
    __tablename__ = 'feedback_records'
    id = Column(Integer, primary_key=True, autoincrement=True)
    call_id = Column(String, ForeignKey('calls.id'), nullable=False)
    field = Column(String, nullable=False)
    old_value = Column(Text, default='')
    new_value = Column(Text, default='')
    corrected_by = Column(String, default='manager')
    created_at = Column(DateTime, default=datetime.utcnow)

class VocabularyModel(Base):
    __tablename__ = 'custom_vocabulary'
    id = Column(Integer, primary_key=True, autoincrement=True)
    term = Column(String, nullable=False, unique=True)
    source = Column(String, default='')
    created_at = Column(DateTime, default=datetime.utcnow)
