"""
Memory Management Utility for MedSafe AI Multi-Agent System
Provides session management, context storage, and agent communication
"""

import logging
import json
import threading
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import uuid
import time

logger = logging.getLogger(__name__)

class MemoryManager:
    """
    Centralized memory management for multi-agent medication safety analysis
    Provides session-based context storage and agent communication
    """
    
    def __init__(self, max_sessions: int = 1000, session_timeout_hours: int = 24):
        """
        Initialize memory manager
        
        Args:
            max_sessions: Maximum number of concurrent sessions
            session_timeout_hours: Hours before session expires
        """
        self.max_sessions = max_sessions
        self.session_timeout = timedelta(hours=session_timeout_hours)
        
        # Thread-safe storage for sessions
        self._sessions = {}
        self._session_metadata = {}
        self._lock = threading.RLock()
        
        # Agent communication channels
        self._agent_channels = {}
        self._message_queues = {}
        
        logger.info(f"Memory manager initialized: max_sessions={max_sessions}, timeout={session_timeout_hours}h")
        
    def create_session(self, medications: List[str], allergies: List[str], 
                      patient_data: Dict[str, Any] = None) -> str:
        """
        Create a new analysis session
        
        Args:
            medications: List of medications to analyze
            allergies: List of patient allergies
            patient_data: Additional patient information
            
        Returns:
            Unique session identifier
        """
        try:
            with self._lock:
                # Clean up expired sessions first
                self._cleanup_expired_sessions()
                
                # Check session limit
                if len(self._sessions) >= self.max_sessions:
                    self._remove_oldest_session()
                
                # Generate unique session ID
                session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
                
                # Initialize session data
                session_data = {
                    "input": {
                        "medications": medications.copy(),
                        "allergies": allergies.copy(),
                        "patient_data": patient_data or {},
                        "timestamp": self.get_timestamp()
                    },
                    "context": {},
                    "agent_states": {},
                    "workflow_status": "initialized",
                    "creation_time": datetime.now(),
                    "last_updated": datetime.now()
                }
                
                # Store session
                self._sessions[session_id] = session_data
                self._session_metadata[session_id] = {
                    "created_at": datetime.now(),
                    "last_accessed": datetime.now(),
                    "access_count": 0,
                    "medications_count": len(medications),
                    "allergies_count": len(allergies)
                }
                
                # Initialize agent communication channels
                self._initialize_session_channels(session_id)
                
                logger.info(f"Session created: {session_id} with {len(medications)} medications, {len(allergies)} allergies")
                return session_id
                
        except Exception as e:
            logger.error(f"Error creating session: {str(e)}")
            raise
            
    def store_context(self, session_id: str, context_key: str, data: Any) -> bool:
        """
        Store context data for a session
        
        Args:
            session_id: Session identifier
            context_key: Context key for the data
            data: Data to store
            
        Returns:
            Success status
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    logger.warning(f"Session not found: {session_id}")
                    return False
                
                # Update session data
                self._sessions[session_id]["context"][context_key] = {
                    "data": data,
                    "timestamp": self.get_timestamp(),
                    "stored_at": datetime.now()
                }
                
                # Update session metadata
                self._sessions[session_id]["last_updated"] = datetime.now()
                self._session_metadata[session_id]["last_accessed"] = datetime.now()
                self._session_metadata[session_id]["access_count"] += 1
                
                logger.debug(f"Context stored: {session_id} -> {context_key}")
                return True
                
        except Exception as e:
            logger.error(f"Error storing context for {session_id}: {str(e)}")
            return False
            
    def get_context(self, session_id: str, context_key: str) -> Any:
        """
        Retrieve context data for a session
        
        Args:
            session_id: Session identifier
            context_key: Context key to retrieve
            
        Returns:
            Context data or None if not found
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    logger.warning(f"Session not found: {session_id}")
                    return None
                
                # Update access metadata
                self._session_metadata[session_id]["last_accessed"] = datetime.now()
                self._session_metadata[session_id]["access_count"] += 1
                
                # Retrieve context
                context_data = self._sessions[session_id]["context"].get(context_key)
                if context_data:
                    return context_data.get("data")
                
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving context for {session_id}: {str(e)}")
            return None
            
    def get_full_context(self, session_id: str) -> Dict[str, Any]:
        """
        Get all context data for a session
        
        Args:
            session_id: Session identifier
            
        Returns:
            Complete context dictionary
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    logger.warning(f"Session not found: {session_id}")
                    return {}
                
                # Update access metadata
                self._session_metadata[session_id]["last_accessed"] = datetime.now()
                self._session_metadata[session_id]["access_count"] += 1
                
                # Extract all context data
                full_context = {}
                for key, context_item in self._sessions[session_id]["context"].items():
                    full_context[key] = context_item.get("data")
                
                return full_context
                
        except Exception as e:
            logger.error(f"Error retrieving full context for {session_id}: {str(e)}")
            return {}
            
    def get_session_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get complete session data including metadata
        
        Args:
            session_id: Session identifier
            
        Returns:
            Complete session data or None if not found
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    return None
                
                # Update access metadata
                self._session_metadata[session_id]["last_accessed"] = datetime.now()
                self._session_metadata[session_id]["access_count"] += 1
                
                # Combine session data with metadata
                session_data = self._sessions[session_id].copy()
                session_data["metadata"] = self._session_metadata[session_id].copy()
                
                return session_data
                
        except Exception as e:
            logger.error(f"Error retrieving session data for {session_id}: {str(e)}")
            return None
            
    def update_workflow_status(self, session_id: str, status: str, agent_name: str = None) -> bool:
        """
        Update workflow status for a session
        
        Args:
            session_id: Session identifier
            status: New workflow status
            agent_name: Name of the agent updating status
            
        Returns:
            Success status
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    logger.warning(f"Session not found: {session_id}")
                    return False
                
                # Update workflow status
                self._sessions[session_id]["workflow_status"] = status
                self._sessions[session_id]["last_updated"] = datetime.now()
                
                # Track agent state if provided
                if agent_name:
                    self._sessions[session_id]["agent_states"][agent_name] = {
                        "status": status,
                        "timestamp": self.get_timestamp(),
                        "updated_at": datetime.now()
                    }
                
                logger.debug(f"Workflow status updated: {session_id} -> {status} (by {agent_name})")
                return True
                
        except Exception as e:
            logger.error(f"Error updating workflow status for {session_id}: {str(e)}")
            return False
            
    def set_agent_state(self, session_id: str, agent_name: str, state: Dict[str, Any]) -> bool:
        """
        Set agent state information
        
        Args:
            session_id: Session identifier
            agent_name: Name of the agent
            state: Agent state data
            
        Returns:
            Success status
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    logger.warning(f"Session not found: {session_id}")
                    return False
                
                # Store agent state
                self._sessions[session_id]["agent_states"][agent_name] = {
                    "state": state,
                    "timestamp": self.get_timestamp(),
                    "updated_at": datetime.now()
                }
                
                self._sessions[session_id]["last_updated"] = datetime.now()
                
                logger.debug(f"Agent state set: {session_id} -> {agent_name}")
                return True
                
        except Exception as e:
            logger.error(f"Error setting agent state for {session_id}: {str(e)}")
            return False
            
    def get_agent_state(self, session_id: str, agent_name: str) -> Optional[Dict[str, Any]]:
        """
        Get agent state information
        
        Args:
            session_id: Session identifier
            agent_name: Name of the agent
            
        Returns:
            Agent state data or None if not found
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    return None
                
                agent_states = self._sessions[session_id]["agent_states"]
                if agent_name in agent_states:
                    return agent_states[agent_name].get("state")
                
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving agent state for {session_id}: {str(e)}")
            return None
            
    def send_agent_message(self, session_id: str, from_agent: str, to_agent: str, message: Dict[str, Any]) -> bool:
        """
        Send message between agents in a session
        
        Args:
            session_id: Session identifier
            from_agent: Sender agent name
            to_agent: Recipient agent name
            message: Message data
            
        Returns:
            Success status
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    logger.warning(f"Session not found: {session_id}")
                    return False
                
                # Initialize message queue if needed
                queue_key = f"{session_id}:{to_agent}"
                if queue_key not in self._message_queues:
                    self._message_queues[queue_key] = []
                
                # Add message to queue
                message_envelope = {
                    "from": from_agent,
                    "to": to_agent,
                    "message": message,
                    "timestamp": self.get_timestamp(),
                    "sent_at": datetime.now()
                }
                
                self._message_queues[queue_key].append(message_envelope)
                
                # Limit queue size
                max_queue_size = 100
                if len(self._message_queues[queue_key]) > max_queue_size:
                    self._message_queues[queue_key] = self._message_queues[queue_key][-max_queue_size:]
                
                logger.debug(f"Agent message sent: {from_agent} -> {to_agent} in {session_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error sending agent message: {str(e)}")
            return False
            
    def get_agent_messages(self, session_id: str, agent_name: str, mark_read: bool = True) -> List[Dict[str, Any]]:
        """
        Get messages for an agent
        
        Args:
            session_id: Session identifier
            agent_name: Agent name to get messages for
            mark_read: Whether to mark messages as read (remove from queue)
            
        Returns:
            List of messages
        """
        try:
            with self._lock:
                queue_key = f"{session_id}:{agent_name}"
                
                if queue_key not in self._message_queues:
                    return []
                
                messages = self._message_queues[queue_key].copy()
                
                if mark_read:
                    self._message_queues[queue_key] = []
                
                return messages
                
        except Exception as e:
            logger.error(f"Error retrieving agent messages: {str(e)}")
            return []
            
    def clear_session(self, session_id: str) -> bool:
        """
        Clear a session and all its data
        
        Args:
            session_id: Session identifier to clear
            
        Returns:
            Success status
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    logger.warning(f"Session not found for clearing: {session_id}")
                    return False
                
                # Remove session data
                del self._sessions[session_id]
                del self._session_metadata[session_id]
                
                # Clean up agent channels and message queues
                self._cleanup_session_channels(session_id)
                
                logger.info(f"Session cleared: {session_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error clearing session {session_id}: {str(e)}")
            return False
            
    def list_sessions(self) -> List[Dict[str, Any]]:
        """
        List all active sessions with basic information
        
        Returns:
            List of session information
        """
        try:
            with self._lock:
                sessions_info = []
                
                for session_id, metadata in self._session_metadata.items():
                    session_info = {
                        "session_id": session_id,
                        "created_at": metadata["created_at"].isoformat(),
                        "last_accessed": metadata["last_accessed"].isoformat(),
                        "access_count": metadata["access_count"],
                        "medications_count": metadata["medications_count"],
                        "allergies_count": metadata["allergies_count"],
                        "workflow_status": self._sessions[session_id].get("workflow_status", "unknown")
                    }
                    sessions_info.append(session_info)
                
                # Sort by last accessed (most recent first)
                sessions_info.sort(key=lambda x: x["last_accessed"], reverse=True)
                
                return sessions_info
                
        except Exception as e:
            logger.error(f"Error listing sessions: {str(e)}")
            return []
            
    def get_memory_stats(self) -> Dict[str, Any]:
        """
        Get memory system statistics
        
        Returns:
            Memory statistics dictionary
        """
        try:
            with self._lock:
                total_sessions = len(self._sessions)
                total_context_items = sum(len(session["context"]) for session in self._sessions.values())
                total_agent_states = sum(len(session["agent_states"]) for session in self._sessions.values())
                total_message_queues = len(self._message_queues)
                total_messages = sum(len(queue) for queue in self._message_queues.values())
                
                # Calculate memory usage approximation
                estimated_memory_mb = (
                    len(json.dumps(self._sessions, default=str)) + 
                    len(json.dumps(self._session_metadata, default=str)) +
                    len(json.dumps(self._message_queues, default=str))
                ) / (1024 * 1024)
                
                return {
                    "total_sessions": total_sessions,
                    "max_sessions": self.max_sessions,
                    "total_context_items": total_context_items,
                    "total_agent_states": total_agent_states,
                    "total_message_queues": total_message_queues,
                    "total_messages": total_messages,
                    "estimated_memory_mb": round(estimated_memory_mb, 2),
                    "session_timeout_hours": self.session_timeout.total_seconds() / 3600,
                    "oldest_session": min(
                        (metadata["created_at"] for metadata in self._session_metadata.values()),
                        default=None
                    ),
                    "newest_session": max(
                        (metadata["created_at"] for metadata in self._session_metadata.values()),
                        default=None
                    )
                }
                
        except Exception as e:
            logger.error(f"Error calculating memory stats: {str(e)}")
            return {"error": str(e)}
            
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions (public method)
        
        Returns:
            Number of sessions cleaned up
        """
        with self._lock:
            return self._cleanup_expired_sessions()
            
    def _cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions (internal method)
        
        Returns:
            Number of sessions cleaned up
        """
        try:
            current_time = datetime.now()
            expired_sessions = []
            
            for session_id, metadata in self._session_metadata.items():
                if current_time - metadata["created_at"] > self.session_timeout:
                    expired_sessions.append(session_id)
            
            # Remove expired sessions
            for session_id in expired_sessions:
                del self._sessions[session_id]
                del self._session_metadata[session_id]
                self._cleanup_session_channels(session_id)
            
            if expired_sessions:
                logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
            
            return len(expired_sessions)
            
        except Exception as e:
            logger.error(f"Error cleaning up expired sessions: {str(e)}")
            return 0
            
    def _remove_oldest_session(self) -> bool:
        """
        Remove the oldest session to make room for new ones
        
        Returns:
            Success status
        """
        try:
            if not self._sessions:
                return False
            
            # Find oldest session
            oldest_session_id = min(
                self._session_metadata.keys(),
                key=lambda sid: self._session_metadata[sid]["created_at"]
            )
            
            # Remove oldest session
            del self._sessions[oldest_session_id]
            del self._session_metadata[oldest_session_id]
            self._cleanup_session_channels(oldest_session_id)
            
            logger.info(f"Removed oldest session to make room: {oldest_session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error removing oldest session: {str(e)}")
            return False
            
    def _initialize_session_channels(self, session_id: str):
        """
        Initialize communication channels for a session
        
        Args:
            session_id: Session identifier
        """
        try:
            # Initialize agent communication channels
            agents = [
                "orchestrator",
                "interaction_scanner", 
                "alt_drug_recommender",
                "patient_safety_checker",
                "coverage_checker",
                "cost_estimator",
                "report_generator"
            ]
            
            for agent in agents:
                channel_key = f"{session_id}:{agent}"
                self._agent_channels[channel_key] = {
                    "created_at": datetime.now(),
                    "message_count": 0
                }
                
                # Initialize message queue
                if channel_key not in self._message_queues:
                    self._message_queues[channel_key] = []
                    
        except Exception as e:
            logger.error(f"Error initializing session channels: {str(e)}")
            
    def _cleanup_session_channels(self, session_id: str):
        """
        Clean up communication channels for a session
        
        Args:
            session_id: Session identifier
        """
        try:
            # Remove agent channels
            channels_to_remove = [key for key in self._agent_channels.keys() if key.startswith(f"{session_id}:")]
            for channel_key in channels_to_remove:
                del self._agent_channels[channel_key]
            
            # Remove message queues
            queues_to_remove = [key for key in self._message_queues.keys() if key.startswith(f"{session_id}:")]
            for queue_key in queues_to_remove:
                del self._message_queues[queue_key]
                
        except Exception as e:
            logger.error(f"Error cleaning up session channels: {str(e)}")
            
    def get_timestamp(self) -> str:
        """
        Get current timestamp in ISO format
        
        Returns:
            Current timestamp string
        """
        return datetime.now().isoformat()
        
    def export_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Export complete session data for backup or analysis
        
        Args:
            session_id: Session identifier
            
        Returns:
            Complete session export or None if not found
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    return None
                
                # Create comprehensive export
                export_data = {
                    "session_id": session_id,
                    "export_timestamp": self.get_timestamp(),
                    "session_data": self._sessions[session_id].copy(),
                    "metadata": self._session_metadata[session_id].copy(),
                    "message_history": {}
                }
                
                # Add message history
                for queue_key, messages in self._message_queues.items():
                    if queue_key.startswith(f"{session_id}:"):
                        agent_name = queue_key.split(":", 1)[1]
                        export_data["message_history"][agent_name] = messages.copy()
                
                # Convert datetime objects to strings for JSON serialization
                export_data = self._serialize_datetime_objects(export_data)
                
                return export_data
                
        except Exception as e:
            logger.error(f"Error exporting session {session_id}: {str(e)}")
            return None
            
    def import_session(self, export_data: Dict[str, Any]) -> bool:
        """
        Import session data from export
        
        Args:
            export_data: Previously exported session data
            
        Returns:
            Success status
        """
        try:
            with self._lock:
                session_id = export_data.get("session_id")
                if not session_id:
                    logger.error("No session_id in import data")
                    return False
                
                # Restore session data
                session_data = export_data.get("session_data", {})
                metadata = export_data.get("metadata", {})
                message_history = export_data.get("message_history", {})
                
                # Convert string timestamps back to datetime objects
                session_data = self._deserialize_datetime_objects(session_data)
                metadata = self._deserialize_datetime_objects(metadata)
                
                # Store restored data
                self._sessions[session_id] = session_data
                self._session_metadata[session_id] = metadata
                
                # Restore message queues
                for agent_name, messages in message_history.items():
                    queue_key = f"{session_id}:{agent_name}"
                    self._message_queues[queue_key] = messages
                
                # Initialize channels
                self._initialize_session_channels(session_id)
                
                logger.info(f"Session imported successfully: {session_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error importing session: {str(e)}")
            return False
            
    def _serialize_datetime_objects(self, obj: Any) -> Any:
        """
        Recursively serialize datetime objects to strings
        
        Args:
            obj: Object to serialize
            
        Returns:
            Serialized object
        """
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, dict):
            return {key: self._serialize_datetime_objects(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._serialize_datetime_objects(item) for item in obj]
        else:
            return obj
            
    def _deserialize_datetime_objects(self, obj: Any) -> Any:
        """
        Recursively deserialize datetime strings back to datetime objects
        
        Args:
            obj: Object to deserialize
            
        Returns:
            Deserialized object
        """
        if isinstance(obj, str):
            # Try to parse as datetime
            try:
                return datetime.fromisoformat(obj)
            except (ValueError, TypeError):
                return obj
        elif isinstance(obj, dict):
            return {key: self._deserialize_datetime_objects(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._deserialize_datetime_objects(item) for item in obj]
        else:
            return obj

# Global memory manager instance
_global_memory_manager = None

def get_memory_manager() -> MemoryManager:
    """
    Get global memory manager instance (singleton pattern)
    
    Returns:
        Global MemoryManager instance
    """
    global _global_memory_manager
    if _global_memory_manager is None:
        _global_memory_manager = MemoryManager()
    return _global_memory_manager

def reset_memory_manager():
    """
    Reset global memory manager (for testing purposes)
    """
    global _global_memory_manager
    _global_memory_manager = None

# Context manager for memory operations
class MemoryContext:
    """
    Context manager for memory operations with automatic cleanup
    """
    
    def __init__(self, medications: List[str], allergies: List[str], 
                 patient_data: Dict[str, Any] = None, auto_cleanup: bool = True):
        """
        Initialize memory context
        
        Args:
            medications: List of medications
            allergies: List of allergies
            patient_data: Additional patient data
            auto_cleanup: Whether to auto-cleanup on exit
        """
        self.medications = medications
        self.allergies = allergies
        self.patient_data = patient_data
        self.auto_cleanup = auto_cleanup
        self.session_id = None
        self.memory_manager = get_memory_manager()
        
    def __enter__(self) -> str:
        """
        Enter context and create session
        
        Returns:
            Session ID
        """
        self.session_id = self.memory_manager.create_session(
            self.medications, self.allergies, self.patient_data
        )
        return self.session_id
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Exit context and optionally cleanup session
        """
        if self.auto_cleanup and self.session_id:
            self.memory_manager.clear_session(self.session_id)

# Utility functions for memory operations
def create_analysis_session(medications: List[str], allergies: List[str], 
                          patient_data: Dict[str, Any] = None) -> str:
    """
    Convenience function to create an analysis session
    
    Args:
        medications: List of medications
        allergies: List of allergies
        patient_data: Additional patient data
        
    Returns:
        Session ID
    """
    memory_manager = get_memory_manager()
    return memory_manager.create_session(medications, allergies, patient_data)

def store_analysis_result(session_id: str, agent_name: str, result: Any) -> bool:
    """
    Convenience function to store analysis result
    
    Args:
        session_id: Session identifier
        agent_name: Name of the agent storing the result
        result: Analysis result to store
        
    Returns:
        Success status
    """
    memory_manager = get_memory_manager()
    return memory_manager.store_context(session_id, agent_name, result)

def get_analysis_result(session_id: str, agent_name: str) -> Any:
    """
    Convenience function to get analysis result
    
    Args:
        session_id: Session identifier
        agent_name: Name of the agent that stored the result
        
    Returns:
        Analysis result or None if not found
    """
    memory_manager = get_memory_manager()
    return memory_manager.get_context(session_id, agent_name)

def cleanup_old_sessions() -> int:
    """
    Convenience function to cleanup old sessions
    
    Returns:
        Number of sessions cleaned up
    """
    memory_manager = get_memory_manager()
    return memory_manager.cleanup_expired_sessions()

# Memory debugging utilities
def debug_memory_state() -> Dict[str, Any]:
    """
    Get debug information about memory state
    
    Returns:
        Debug information dictionary
    """
    memory_manager = get_memory_manager()
    stats = memory_manager.get_memory_stats()
    
    debug_info = {
        "memory_stats": stats,
        "active_sessions": memory_manager.list_sessions(),
        "system_info": {
            "timestamp": memory_manager.get_timestamp(),
            "memory_manager_type": type(memory_manager).__name__
        }
    }
    
    return debug_info

def log_memory_usage():
    """
    Log current memory usage for monitoring
    """
    try:
        debug_info = debug_memory_state()
        stats = debug_info["memory_stats"]
        
        logger.info(f"Memory Usage: {stats['total_sessions']} sessions, "
                   f"{stats['estimated_memory_mb']} MB, "
                   f"{stats['total_context_items']} context items")
                   
    except Exception as e:
        logger.error(f"Error logging memory usage: {str(e)}")
