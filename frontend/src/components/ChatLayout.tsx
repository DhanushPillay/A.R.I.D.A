"use client";

import { useState, useEffect, useCallback } from "react";
import { Sidebar } from "./Sidebar";
import RuixenMoonChat from "@/components/ui/ruixen-moon-chat";

interface Conversation {
  id: string;
  title: string;
  createdAt: string;
}

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

interface ChatAction {
  type: "open_url";
  url: string;
}

interface ChatApiResponse {
  response: string;
  intent: string;
  actions: ChatAction[];
  conversationId: string;
  searchedWeb: boolean;
  model: string;
}

type SearchMode = "auto" | "search" | "deep_research";
type ModelMode = "auto" | "fast" | "reasoning" | "coding" | "writing";

export function ChatLayout() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [modelMode, setModelMode] = useState<ModelMode>("fast");
  const [abortController, setAbortController] = useState<AbortController | null>(null);
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    fetchConversations();
  }, []);

  useEffect(() => {
    if (activeId) {
      loadConversation(activeId);
    } else {
      setMessages([]);
    }
  }, [activeId]);

  const fetchConversations = async () => {
    try {
      const res = await fetch("/api/conversations");
      const data = await res.json();
      setConversations(data);
    } catch {
      console.error("Failed to load conversations");
    }
  };

  const loadConversation = async (convId: string) => {
    try {
      const res = await fetch(`/api/conversations/${convId}`);
      const data = await res.json();
      if (data.messages) {
        const loaded: ChatMessage[] = data.messages.map((m: { role: string; content: string }) => ({
          role: m.role as "user" | "assistant",
          content: m.content,
        }));
        setMessages(loaded);
      }
    } catch {
      console.error("Failed to load conversation");
    }
  };

  const sendMessage = useCallback(async (message: string): Promise<string> => {
    const controller = new AbortController();
    setAbortController(controller);
    setSearching(true);

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message,
          conversationId: activeId,
          modelMode,
        }),
        signal: controller.signal,
      });
      const data: ChatApiResponse = await res.json();

      if (!activeId && data.conversationId) {
        setActiveId(data.conversationId);
      }

      fetchConversations();

      if (data.actions) {
        for (const action of data.actions) {
          if (action.type === "open_url" && action.url) {
            window.open(action.url, "_blank");
          }
        }
      }

      return data.response;
    } finally {
      setAbortController(null);
      setSearching(false);
    }
  }, [activeId, modelMode]);

  const handleStop = () => {
    abortController?.abort();
    setAbortController(null);
  };

  const handleRegenerate = async (index: number) => {
    const userMsg = messages[index];
    if (!userMsg || userMsg.role !== "user") return;

    setMessages(prev => prev.slice(0, index));
    try {
      const response = await sendMessage(userMsg.content);
      const assistantMsg: ChatMessage = { role: "assistant", content: response };
      setMessages(prev => [...prev, assistantMsg]);
    } catch {
      const errorMsg: ChatMessage = { role: "assistant", content: "Regeneration failed." };
      setMessages(prev => [...prev, errorMsg]);
    }
  };

  const handleNew = async () => {
    try {
      const res = await fetch("/api/conversations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: "New chat" }),
      });
      const conv = await res.json();
      setConversations((prev) => [conv, ...prev]);
      setActiveId(conv.id);
      setMessages([]);
    } catch {
      console.error("Failed to create conversation");
    }
  };

  const handleSelect = (id: string) => {
    setActiveId(id);
  };

  const handleDelete = async (id: string) => {
    try {
      await fetch(`/api/conversations/${id}`, { method: "DELETE" });
      setConversations((prev) => prev.filter((c) => c.id !== id));
      if (activeId === id) {
        setActiveId(null);
        setMessages([]);
      }
    } catch {
      console.error("Failed to delete conversation");
    }
  };

  return (
    <div className="flex w-screen h-screen overflow-hidden bg-[#0a0a0f]">
      <Sidebar
        conversations={conversations}
        activeId={activeId}
        onSelect={handleSelect}
        onNew={handleNew}
        onDelete={handleDelete}
        collapsed={sidebarCollapsed}
        onToggle={() => setSidebarCollapsed(!sidebarCollapsed)}
      />
      <div className="flex-1 min-w-0">
        <RuixenMoonChat
          onSend={sendMessage}
          messages={messages}
          setMessages={setMessages}
          conversationId={activeId}
          searching={searching}
          modelMode={modelMode}
          setModelMode={setModelMode}
          onStop={handleStop}
          onRegenerate={handleRegenerate}
        />
      </div>
    </div>
  );
}
