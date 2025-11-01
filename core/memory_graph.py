"""
Temporal Memory Graph implementation for the MoA framework.

Manages episodic, semantic, procedural, and reflective memory types
with time-weighted causal links.
"""

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import json


class MemoryType(Enum):
    """Types of memory in the temporal graph."""
    EPISODIC = "episodic"      # Specific events and experiences
    SEMANTIC = "semantic"      # General knowledge and facts
    PROCEDURAL = "procedural"  # Skills and procedures
    REFLECTIVE = "reflective"  # Meta-cognitive insights


@dataclass
class MemoryNode:
    """A node in the temporal memory graph."""
    id: str
    memory_type: MemoryType
    content: Dict[str, Any]
    timestamp: datetime
    importance: float = 0.5
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    tags: List[str] = field(default_factory=list)


@dataclass
class CausalLink:
    """A causal link between memory nodes."""
    source_id: str
    target_id: str
    strength: float
    link_type: str
    timestamp: datetime


class TemporalMemoryGraph:
    """
    Manages the temporal memory graph with time-weighted causal links.
    
    Provides episodic, semantic, procedural, and reflective memory storage
    with automatic decay and importance-based retrieval.
    """
    
    def __init__(self, decay_factor: float = 0.99, max_nodes: int = 10000):
        self.nodes: Dict[str, MemoryNode] = {}
        self.links: List[CausalLink] = []
        self.decay_factor = decay_factor
        self.max_nodes = max_nodes
        
    def add_memory(
        self, 
        memory_id: str,
        memory_type: MemoryType,
        content: Dict[str, Any],
        importance: float = 0.5,
        tags: Optional[List[str]] = None
    ) -> MemoryNode:
        """Add a new memory node to the graph."""
        node = MemoryNode(
            id=memory_id,
            memory_type=memory_type,
            content=content,
            timestamp=datetime.now(),
            importance=importance,
            tags=tags or []
        )
        
        self.nodes[memory_id] = node
        self._manage_capacity()
        return node
    
    def add_causal_link(
        self,
        source_id: str,
        target_id: str,
        strength: float,
        link_type: str = "causal"
    ) -> CausalLink:
        """Add a causal link between two memory nodes."""
        link = CausalLink(
            source_id=source_id,
            target_id=target_id,
            strength=strength,
            link_type=link_type,
            timestamp=datetime.now()
        )
        
        self.links.append(link)
        return link
    
    def retrieve_memories(
        self,
        query_tags: Optional[List[str]] = None,
        memory_type: Optional[MemoryType] = None,
        limit: int = 10,
        time_window: Optional[timedelta] = None
    ) -> List[MemoryNode]:
        """Retrieve memories based on criteria with time-weighted importance."""
        candidates = list(self.nodes.values())
        
        # Filter by memory type
        if memory_type:
            candidates = [n for n in candidates if n.memory_type == memory_type]
        
        # Filter by time window
        if time_window:
            cutoff = datetime.now() - time_window
            candidates = [n for n in candidates if n.timestamp >= cutoff]
        
        # Filter by tags
        if query_tags:
            candidates = [
                n for n in candidates 
                if any(tag in n.tags for tag in query_tags)
            ]
        
        # Calculate time-weighted importance
        now = datetime.now()
        for node in candidates:
            time_diff = (now - node.timestamp).total_seconds() / 3600  # hours
            node.weighted_importance = node.importance * (self.decay_factor ** time_diff)
        
        # Sort by weighted importance and access patterns
        candidates.sort(
            key=lambda n: (n.weighted_importance, n.access_count), 
            reverse=True
        )
        
        # Update access statistics
        for node in candidates[:limit]:
            node.access_count += 1
            node.last_accessed = now
        
        return candidates[:limit]
    
    def get_related_memories(self, memory_id: str, depth: int = 2) -> List[MemoryNode]:
        """Get memories related through causal links."""
        if memory_id not in self.nodes:
            return []
        
        related_ids = set()
        current_level = {memory_id}
        
        for _ in range(depth):
            next_level = set()
            for node_id in current_level:
                # Find outgoing links
                for link in self.links:
                    if link.source_id == node_id:
                        next_level.add(link.target_id)
                    elif link.target_id == node_id:
                        next_level.add(link.source_id)
            
            related_ids.update(next_level)
            current_level = next_level
        
        related_ids.discard(memory_id)  # Remove original node
        return [self.nodes[node_id] for node_id in related_ids if node_id in self.nodes]
    
    def _manage_capacity(self):
        """Remove least important memories when at capacity."""
        if len(self.nodes) <= self.max_nodes:
            return
        
        # Calculate current importance scores
        now = datetime.now()
        scored_nodes = []
        
        for node in self.nodes.values():
            time_diff = (now - node.timestamp).total_seconds() / 3600
            score = node.importance * (self.decay_factor ** time_diff)
            scored_nodes.append((score, node.id))
        
        # Sort by score and remove lowest
        scored_nodes.sort()
        to_remove = len(self.nodes) - self.max_nodes
        
        for _, node_id in scored_nodes[:to_remove]:
            # Remove node and associated links
            del self.nodes[node_id]
            self.links = [
                link for link in self.links 
                if link.source_id != node_id and link.target_id != node_id
            ]
    
    def export_state(self) -> Dict[str, Any]:
        """Export the current state of the memory graph."""
        return {
            "nodes": {
                node_id: {
                    "memory_type": node.memory_type.value,
                    "content": node.content,
                    "timestamp": node.timestamp.isoformat(),
                    "importance": node.importance,
                    "access_count": node.access_count,
                    "last_accessed": node.last_accessed.isoformat() if node.last_accessed else None,
                    "tags": node.tags
                }
                for node_id, node in self.nodes.items()
            },
            "links": [
                {
                    "source_id": link.source_id,
                    "target_id": link.target_id,
                    "strength": link.strength,
                    "link_type": link.link_type,
                    "timestamp": link.timestamp.isoformat()
                }
                for link in self.links
            ]
        }