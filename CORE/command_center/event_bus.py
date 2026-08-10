#!/usr/bin/env python3
"""
HERMES Command Center — Event Bus

Central event system. All important state changes emit events that are:
1. Persisted to the DB (events table) for replay/audit
2. Broadcast to live subscribers (WebSocket clients, in-process listeners)

Event types (per spec §7):
  goal.created, goal.updated, goal.completed, goal.failed
  task.created, task.assigned, task.started, task.completed, task.failed,
  task.retrying, task.blocked, task.handoff
  agent.started, agent.stopped, agent.crashed
  tool.started, tool.completed, tool.failed
  approval.requested, approval.approved, approval.rejected, approval.expired
  memory.created, memory.updated, memory.deleted
  skill.created, skill.updated, skill.tested, skill.failed
  deployment.started, deployment.completed, deployment.failed
"""
import threading
import json
import time
from typing import Any, Callable

# Event type taxonomy — used for validation and dispatch
EVENT_TYPES = {
    "goal.created", "goal.updated", "goal.completed", "goal.failed",
    "task.created", "task.assigned", "task.started", "task.completed", "task.failed",
    "task.retrying", "task.blocked", "task.handoff",
    "agent.started", "agent.stopped", "agent.crashed",
    "tool.started", "tool.completed", "tool.failed",
    "approval.requested", "approval.approved", "approval.rejected", "approval.expired",
    "memory.created", "memory.updated", "memory.deleted",
    "skill.created", "skill.updated", "skill.tested", "skill.failed",
    "deployment.started", "deployment.completed", "deployment.failed",
}


class EventBus:
    """
    In-process event bus with persistence + WebSocket broadcast.

    Subscribers register handlers for specific event types (or "*" for all).
    Every event is persisted to the DB events table and broadcast to
    subscribers synchronously (for in-process) or queued (for WebSocket).
    """

    def __init__(self, db=None):
        self._db = db
        self._subscribers: dict[str, list[Callable]] = {}
        self._ws_clients: list = []  # WebSocket connections
        self._lock = threading.RLock()
        self._counter = 0  # for ordering events with same timestamp

    def subscribe(self, event_type: str, handler: Callable[[dict], None]) -> Callable:
        """
        Register a handler for an event type.
        Returns an unsubscribe function.
        """
        with self._lock:
            key = event_type if event_type else "*"
            self._subscribers.setdefault(key, []).append(handler)

        def unsubscribe():
            with self._lock:
                if key in self._subscribers:
                    try:
                        self._subscribers[key].remove(handler)
                    except ValueError:
                        pass
        return unsubscribe

    def subscribe_all(self, handler: Callable[[dict], None]) -> Callable:
        """Subscribe to all event types."""
        return self.subscribe("*", handler)

    def register_ws(self, ws_client) -> None:
        """Register a WebSocket client for real-time event broadcast."""
        with self._lock:
            self._ws_clients.append(ws_client)

    def unregister_ws(self, ws_client) -> None:
        """Remove a WebSocket client."""
        with self._lock:
            if ws_client in self._ws_clients:
                self._ws_clients.remove(ws_client)

    def emit(self, event_type: str, aggregate_type: str = None,
             aggregate_id: str = None, payload: dict = None) -> str:
        """
        Emit an event. Persists to DB and broadcasts to all subscribers.
        Returns the event_id.
        """
        if event_type not in EVENT_TYPES:
            # Allow unknown events but warn — deny by default could be stricter
            pass  # We accept unknown events for extensibility

        event = {
            "event_type": event_type,
            "aggregate_type": aggregate_type or "",
            "aggregate_id": aggregate_id or "",
            "payload": payload or {},
            "timestamp": time.time(),
        }

        # Persist to DB
        eid = None
        if self._db:
            eid = self._db.event_emit(
                event_type=event_type,
                aggregate_type=aggregate_type or "",
                aggregate_id=aggregate_id or "",
                payload=payload or {},
            )
            event["event_id"] = eid
        else:
            from db import _uid
            eid = _uid("evt")
            event["event_id"] = eid

        # Dispatch to subscribers
        self._dispatch(event)

        return eid

    def _dispatch(self, event: dict) -> None:
        """Dispatch event to all matching subscribers + WebSocket clients."""
        # In-process subscribers
        handlers_to_call = []
        with self._lock:
            # Specific event type handlers
            handlers_to_call.extend(self._subscribers.get(event["event_type"], []))
            # Wildcard handlers (all events)
            handlers_to_call.extend(self._subscribers.get("*", []))

            # Snapshot WS clients
            ws_clients = list(self._ws_clients)

        for handler in handlers_to_call:
            try:
                handler(event)
            except Exception as e:
                # Don't let a handler crash kill dispatch
                import traceback
                traceback.print_exc()

        # Broadcast to WebSocket clients
        if ws_clients:
            self._broadcast_ws(event, ws_clients)

    def _broadcast_ws(self, event: dict, ws_clients: list) -> None:
        """Send event to all WebSocket clients (non-blocking, best-effort)."""
        data = json.dumps(event, ensure_ascii=False, default=str)
        for ws in ws_clients:
            try:
                if hasattr(ws, "send"):
                    ws.send(data)
            except Exception:
                # Client disconnected — clean up on next cycle
                pass

    def emit_goal_event(self, action: str, goal: dict) -> str:
        """Convenience: emit goal.lifecycle events."""
        return self.emit(
            f"goal.{action}",
            aggregate_type="goal",
            aggregate_id=goal.get("goal_id", ""),
            payload={"goal": {k: v for k, v in goal.items() if k != "tasks"}},
        )

    def emit_task_event(self, action: str, task: dict) -> str:
        """Convenience: emit task.lifecycle events."""
        return self.emit(
            f"task.{action}",
            aggregate_type="task",
            aggregate_id=task.get("task_id", ""),
            payload={
                "task": task,
                "goal_id": task.get("goal_id", ""),
                "assigned_agent": task.get("assigned_agent", ""),
            },
        )

    def emit_agent_event(self, action: str, agent: dict) -> str:
        """Convenience: emit agent.lifecycle events."""
        return self.emit(
            f"agent.{action}",
            aggregate_type="agent",
            aggregate_id=agent.get("agent_id", ""),
            payload={"agent": agent},
        )

    def emit_run_event(self, action: str, run: dict) -> str:
        """Convenience: emit run lifecycle events."""
        return self.emit(
            f"run.{action}",
            aggregate_type="run",
            aggregate_id=run.get("run_id", ""),
            payload={"run": run},
        )

    def emit_command_event(self, action: str, cmd_id: str, task_id: str = "",
                           agent_id: str = "", command: str = "", **extra) -> str:
        """Convenience: emit command audit events."""
        return self.emit(
            f"command.{action}",
            aggregate_type="command",
            aggregate_id=cmd_id,
            payload={
                "command": command,
                "task_id": task_id,
                "agent_id": agent_id,
                **extra,
            },
        )


# ---- Lightweight WebSocket broadcaster (stdlib only) ----
class SimpleWSEventServer:
    """
    Minimal WebSocket server using asyncio + stdlib.
    Broadcasts events to connected clients. No external dependencies.
    """

    def __init__(self, event_bus: EventBus, host="127.0.0.1", port=8770):
        self.event_bus = event_bus
        self.host = host
        self.port = port
        self._ws_clients: list = []
        self._lock = threading.Lock()
        # Register as WS client receiver
        event_bus.register_ws(self)

    @property
    def is_ws_client(self):
        return True

    def send(self, data):
        """Broadcast to all connected clients."""
        with self._lock:
            clients = list(self._ws_clients)
        for ws in clients:
            try:
                if not ws.closed:
                    ws.send(data)
            except Exception:
                pass

    def start(self):
        """Start the WebSocket server in a background thread."""
        import asyncio
        import websockets
        try:
            ws_mod = websockets
        except ImportError:
            # Use a simpler approach — just a basic HTTP long-poll if websockets not available
            print("[EventBus] websockets library not available — WS disabled")
            return self

        async def handler(websocket, path):
            with self._lock:
                self._ws_clients.append(websocket)
            try:
                await websocket.wait_closed()
            finally:
                with self._lock:
                    if websocket in self._ws_clients:
                        self._ws_clients.remove(websocket)

        async def serve():
            async with ws_mod.serve(handler, self.host, self.port):
                await asyncio.Future()  # run forever

        self._thread = threading.Thread(target=lambda: asyncio.run(serve()), daemon=True)
        self._thread.start()
        print(f"[EventBus] WebSocket server on ws://{self.host}:{self.port}")
        return self
