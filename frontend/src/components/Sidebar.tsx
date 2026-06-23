"use client";

import { useState, useRef, useEffect } from "react";
import { cn } from "@/lib/utils";
import {
  PlusIcon,
  SearchIcon,
  MessageSquareIcon,
  Trash2Icon,
  PanelLeftCloseIcon,
  PanelLeftOpenIcon,
  SettingsIcon,
} from "lucide-react";

interface Conversation {
  id: string;
  title: string;
  createdAt: string;
}

interface SidebarProps {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
  collapsed: boolean;
  onToggle: () => void;
}

export function Sidebar({
  conversations,
  activeId,
  onSelect,
  onNew,
  onDelete,
  collapsed,
  onToggle,
}: SidebarProps) {
  const [searchQuery, setSearchQuery] = useState("");
  const [hoveredId, setHoveredId] = useState<string | null>(null);
  const searchInputRef = useRef<HTMLInputElement>(null);

  const filtered = conversations.filter((c) =>
    c.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  // Group conversations by date
  const grouped = groupByDate(filtered);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "b") {
        e.preventDefault();
        onToggle();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [onToggle]);

  if (collapsed) {
    return (
      <div className="w-[50px] h-full bg-gradient-to-b from-[#111115] to-[#0a0a12] border-r border-violet-500/10 shadow-[1px_0_15px_-3px_rgba(139,92,246,0.12)] flex flex-col items-center py-3 gap-4">
        <button
          onClick={onToggle}
          className="p-2 rounded-lg text-white/50 hover:text-white hover:bg-violet-500/10 transition-colors"
          title="Open sidebar"
        >
          <PanelLeftOpenIcon className="w-5 h-5" />
        </button>
        <button
          onClick={onNew}
          className="p-2 rounded-lg text-white/50 hover:text-white hover:bg-violet-500/10 transition-colors"
          title="New chat"
        >
          <PlusIcon className="w-5 h-5" />
        </button>
        <div className="flex-1" />
        <button
          className="p-2 rounded-lg text-white/50 hover:text-white hover:bg-violet-500/10 transition-colors"
          title="Settings"
        >
          <SettingsIcon className="w-5 h-5" />
        </button>
      </div>
    );
  }

  return (
    <div className="w-[260px] h-full bg-gradient-to-b from-[#111115] via-[#0d0d0f] to-[#0a0a12] border-r border-violet-500/10 shadow-[1px_0_15px_-3px_rgba(139,92,246,0.12)] flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between p-3 border-b border-violet-500/10">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-violet-500/30 to-violet-500/10 shadow-[0_0_12px_rgba(139,92,246,0.25)] flex items-center justify-center">
            <span className="text-xs font-bold text-violet-400">A</span>
          </div>
          <span className="text-sm font-medium text-white/90">A.R.I.D.A</span>
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={onNew}
            className="p-1.5 rounded-lg text-white/50 hover:text-white hover:bg-violet-500/10 hover:shadow-[0_0_12px_rgba(139,92,246,0.2)] transition-all"
            title="New chat"
          >
            <PlusIcon className="w-4 h-4" />
          </button>
          <button
            onClick={onToggle}
            className="p-1.5 rounded-lg text-white/50 hover:text-white hover:bg-violet-500/10 transition-colors"
            title="Close sidebar"
          >
            <PanelLeftCloseIcon className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Search */}
      <div className="px-3 py-2">
        <div className="relative">
          <SearchIcon className="absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-white/30" />
          <input
            ref={searchInputRef}
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search chats"
            className="w-full pl-8 pr-3 py-1.5 rounded-lg bg-white/5 border border-white/5 text-sm text-white/80 placeholder:text-white/30 focus:outline-none focus:ring-1 focus:ring-violet-500/30 focus:border-violet-500/20 transition-all"
          />
        </div>
      </div>

      {/* Chat list */}
      <div className="flex-1 overflow-y-auto px-2 py-1">
        {Object.entries(grouped).map(([label, items]) => (
          <div key={label} className="mb-3">
            <div className="px-2 py-1 text-xs font-medium text-violet-400/40 uppercase tracking-wider">
              {label}
            </div>
            {items.map((conv) => (
              <div
                key={conv.id}
                onMouseEnter={() => setHoveredId(conv.id)}
                onMouseLeave={() => setHoveredId(null)}
                onClick={() => onSelect(conv.id)}
                className={cn(
                  "group flex items-center gap-2 px-2 py-2 rounded-lg cursor-pointer transition-colors",
                  activeId === conv.id
                    ? "bg-violet-500/10 text-white border-l-2 border-violet-500"
                    : "text-white/60 hover:bg-violet-500/[0.07] hover:text-white/80"
                )}
              >
                <MessageSquareIcon className="w-4 h-4 flex-shrink-0 opacity-50" />
                <span className="text-sm truncate flex-1">{conv.title}</span>
                {hoveredId === conv.id && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDelete(conv.id);
                    }}
                    className="p-1 rounded text-white/30 hover:text-red-400 hover:bg-red-500/10 transition-colors"
                    title="Delete"
                  >
                    <Trash2Icon className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            ))}
          </div>
        ))}
        {filtered.length === 0 && (
          <div className="px-2 py-8 text-center text-sm text-white/30">
            {searchQuery ? "No chats found" : "No conversations yet"}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="p-3 border-t border-violet-500/10">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-violet-500 to-cyan-500 flex items-center justify-center">
            <span className="text-xs font-semibold text-white">D</span>
          </div>
          <div className="flex-1 min-w-0">
            <div className="text-sm font-medium text-white/90 truncate">dhanush_pillay</div>
            <div className="text-xs text-white/40">Free</div>
          </div>
          <button
            className="px-2 py-1 rounded text-xs text-white/50 hover:text-white hover:bg-violet-500/10 transition-colors"
            title="Settings"
          >
            <SettingsIcon className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}

function groupByDate(conversations: Conversation[]): Record<string, Conversation[]> {
  const now = new Date();
  const groups: Record<string, Conversation[]> = {};

  for (const conv of conversations) {
    const date = new Date(conv.createdAt);
    const diffDays = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60 * 24));

    let label: string;
    if (diffDays === 0) label = "Today";
    else if (diffDays === 1) label = "Yesterday";
    else if (diffDays < 7) label = "Previous 7 days";
    else if (diffDays < 30) label = "Previous 30 days";
    else label = "Older";

    if (!groups[label]) groups[label] = [];
    groups[label].push(conv);
  }

  return groups;
}
