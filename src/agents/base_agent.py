"""Base Agent for Autonomous Procurement System"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from loguru import logger
import asyncio


class AgentConfig(BaseModel):
    """Configuration for an agent"""
    name: str
    model: str = "claude-3-5-sonnet-20241022"
    temperature: float = 0.7
    max_iterations: int = 10
    timeout: int = 300  # seconds
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AgentState(BaseModel):
    """State of an agent during execution"""
    agent_id: str
    status: str = "idle"  # idle, running, completed, failed
    iteration: int = 0
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    memory: Dict[str, Any] = Field(default_factory=dict)


class BaseAgent(ABC):
    """
    Base class for all autonomous agents in the procurement system.
    Agents are autonomous entities that can perceive, reason, and act.
    """

    def __init__(self, config: AgentConfig, knowledge_graph: Any):
        self.config = config
        self.knowledge_graph = knowledge_graph
        self.state = AgentState(agent_id=config.name)
        self.tools: List[Any] = []
        logger.info(f"Initialized agent: {config.name}")

    @abstractmethod
    async def perceive(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perceive the environment and gather relevant information.

        Args:
            context: Current context and input data

        Returns:
            Perceived information and observations
        """
        pass

    @abstractmethod
    async def reason(self, observations: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reason about the observations and determine actions.

        Args:
            observations: Information gathered from perception

        Returns:
            Reasoning results and planned actions
        """
        pass

    @abstractmethod
    async def act(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the planned actions.

        Args:
            actions: Actions to perform

        Returns:
            Results of the actions
        """
        pass

    async def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main execution loop for the agent.
        Implements the Perceive-Reason-Act cycle.

        Args:
            context: Initial context and input

        Returns:
            Final result of the agent's execution
        """
        self.state.status = "running"
        self.state.start_time = datetime.utcnow()

        try:
            logger.info(f"Agent {self.config.name} starting execution")

            for iteration in range(self.config.max_iterations):
                self.state.iteration = iteration + 1

                # Perceive
                logger.debug(f"Agent {self.config.name} perceiving (iteration {iteration + 1})")
                observations = await self.perceive(context)

                # Store in memory
                self.state.memory[f"observations_{iteration}"] = observations

                # Reason
                logger.debug(f"Agent {self.config.name} reasoning")
                reasoning = await self.reason(observations)
                self.state.memory[f"reasoning_{iteration}"] = reasoning

                # Check if agent decided to stop
                if reasoning.get("should_stop", False):
                    logger.info(f"Agent {self.config.name} decided to stop")
                    break

                # Act
                logger.debug(f"Agent {self.config.name} acting")
                result = await self.act(reasoning.get("actions", {}))
                self.state.memory[f"result_{iteration}"] = result

                # Update context for next iteration
                context.update(result)

                # Check if task is complete
                if result.get("task_complete", False):
                    self.state.result = result
                    break

            self.state.status = "completed"
            self.state.end_time = datetime.utcnow()
            logger.info(f"Agent {self.config.name} completed successfully")

            return self.state.result or {"status": "completed", "iterations": self.state.iteration}

        except Exception as e:
            self.state.status = "failed"
            self.state.error = str(e)
            self.state.end_time = datetime.utcnow()
            logger.error(f"Agent {self.config.name} failed: {e}")
            raise

    def get_state(self) -> AgentState:
        """Get the current state of the agent"""
        return self.state

    def reset(self):
        """Reset the agent state"""
        self.state = AgentState(agent_id=self.config.name)
        logger.info(f"Agent {self.config.name} reset")
