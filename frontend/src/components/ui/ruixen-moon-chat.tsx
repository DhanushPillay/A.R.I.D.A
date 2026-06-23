"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import {
  ArrowUpIcon,
  SquareIcon,
  PaperclipIcon,
  MicIcon,
  GlobeIcon,
  FlaskConicalIcon,
  CopyIcon,
  RotateCcwIcon,
  ThumbsUpIcon,
  ThumbsDownIcon,
  CheckIcon,
  ChevronDownIcon,
  ZapIcon,
  BrainIcon,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

interface AutoResizeProps {
  minHeight: number;
  maxHeight?: number;
}

function useAutoResizeTextarea({ minHeight, maxHeight }: AutoResizeProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const adjustHeight = useCallback(
    (reset?: boolean) => {
      const textarea = textareaRef.current;
      if (!textarea) return;

      if (reset) {
        textarea.style.height = `${minHeight}px`;
        return;
      }

      textarea.style.height = `${minHeight}px`;
      const newHeight = Math.max(
        minHeight,
        Math.min(textarea.scrollHeight, maxHeight ?? Infinity)
      );
      textarea.style.height = `${newHeight}px`;
    },
    [minHeight, maxHeight]
  );

  useEffect(() => {
    if (textareaRef.current) textareaRef.current.style.height = `${minHeight}px`;
  }, [minHeight]);

  return { textareaRef, adjustHeight };
}

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

type SearchMode = "auto" | "search" | "deep_research";
type ModelMode = "fast" | "reasoning";

interface RuixenMoonChatProps {
  onSend?: (message: string) => Promise<string>;
  messages?: ChatMessage[];
  setMessages?: React.Dispatch<React.SetStateAction<ChatMessage[]>>;
  conversationId?: string | null;
  searchMode?: SearchMode;
  setSearchMode?: (mode: SearchMode) => void;
  modelMode?: ModelMode;
  setModelMode?: (mode: ModelMode) => void;
  onStop?: () => void;
  onRegenerate?: (index: number) => void;
}

export default function RuixenMoonChat({
  onSend,
  messages: externalMessages,
  setMessages: setExternalMessages,
  conversationId,
  searchMode = "auto",
  setSearchMode,
  modelMode = "fast",
  setModelMode,
  onStop,
  onRegenerate,
}: RuixenMoonChatProps) {
  const [internalMessages, setInternalMessages] = useState<ChatMessage[]>([]);
  const [message, setMessage] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null);
  const [showModelDropdown, setShowModelDropdown] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const { textareaRef, adjustHeight } = useAutoResizeTextarea({
    minHeight: 48,
    maxHeight: 150,
  });

  const messages = externalMessages ?? internalMessages;
  const setMessages = setExternalMessages ?? setInternalMessages;
  const hasMessages = messages.length > 0;

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  useEffect(() => {
    if (conversationId === null) {
      setMessages([]);
    }
  }, [conversationId, setMessages]);

  const handleSend = async () => {
    const text = message.trim();
    if (!text || isTyping) return;

    const userMsg: ChatMessage = { role: "user", content: text };
    setMessages(prev => [...prev, userMsg]);
    setMessage("");
    adjustHeight(true);
    setIsTyping(true);

    try {
      if (onSend) {
        const response = await onSend(text);
        const assistantMsg: ChatMessage = { role: "assistant", content: response };
        setMessages(prev => [...prev, assistantMsg]);
      }
    } catch {
      const errorMsg: ChatMessage = { role: "assistant", content: "Something went wrong. Is the backend running?" };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleCopy = async (text: string, index: number) => {
    await navigator.clipboard.writeText(text);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  const fillInput = (text: string) => {
    setMessage(text + " ");
    textareaRef.current?.focus();
  };

  return (
    <div
      className="relative w-full h-screen bg-cover bg-[position:65%_center] flex flex-col items-center"
      style={{
        backgroundImage:
          "url('https://pub-940ccf6255b54fa799a9b01050e6c227.r2.dev/ruixen_moon_2.png')",
        backgroundAttachment: "fixed",
      }}
    >
      {/* Chat messages */}
      {hasMessages && (
        <div className="w-full max-w-3xl flex-1 overflow-y-auto pt-24 pb-8 px-4">
          <div className="space-y-4">
            <AnimatePresence>
              {messages.map((msg, i) => (
                <motion.div
                  key={i}
                  className={cn(
                    "flex gap-3 group",
                    msg.role === "user" ? "justify-end" : "justify-start"
                  )}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.3 }}
                >
                  {msg.role === "assistant" && (
                    <div className="w-7 h-7 rounded-lg bg-violet-500/20 flex items-center justify-center flex-shrink-0 mt-1">
                      <span className="text-xs font-semibold text-violet-300">A</span>
                    </div>
                  )}
                  <div className="relative max-w-[80%]">
                    <div className={cn(
                      "px-4 py-3 rounded-2xl text-sm leading-relaxed",
                      msg.role === "user"
                        ? "bg-white/10 border border-white/10 text-white/90"
                        : "bg-black/40 border border-white/5 text-white/80"
                    )}>
                      {msg.content}
                    </div>

                    {/* Assistant message toolbar */}
                    {msg.role === "assistant" && (
                      <div className="flex items-center gap-1 mt-1 opacity-0 group-hover:opacity-100 transition-opacity">
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-6 px-2 text-neutral-500 hover:text-white hover:bg-white/10"
                          onClick={() => handleCopy(msg.content, i)}
                        >
                          {copiedIndex === i ? (
                            <CheckIcon className="w-3 h-3" />
                          ) : (
                            <CopyIcon className="w-3 h-3" />
                          )}
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-6 px-2 text-neutral-500 hover:text-white hover:bg-white/10"
                          onClick={() => onRegenerate?.(i)}
                        >
                          <RotateCcwIcon className="w-3 h-3" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-6 px-2 text-neutral-500 hover:text-white hover:bg-white/10"
                        >
                          <ThumbsUpIcon className="w-3 h-3" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-6 px-2 text-neutral-500 hover:text-white hover:bg-white/10"
                        >
                          <ThumbsDownIcon className="w-3 h-3" />
                        </Button>
                      </div>
                    )}
                  </div>
                  {msg.role === "user" && (
                    <div className="w-7 h-7 rounded-lg bg-cyan-500/20 flex items-center justify-center flex-shrink-0 mt-1">
                      <span className="text-xs font-semibold text-cyan-300">U</span>
                    </div>
                  )}
                </motion.div>
              ))}
            </AnimatePresence>

            {isTyping && (
              <motion.div
                className="flex gap-3"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <div className="w-7 h-7 rounded-lg bg-violet-500/20 flex items-center justify-center flex-shrink-0 mt-1">
                  <span className="text-xs font-semibold text-violet-300">A</span>
                </div>
                <div className="bg-black/40 border border-white/5 rounded-2xl px-4 py-3 flex items-center gap-2">
                  <span className="text-sm text-white/50">Thinking</span>
                  <TypingDots />
                </div>
              </motion.div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>
      )}

      {/* Centered title */}
      {!hasMessages && (
        <div className="flex-1 w-full flex flex-col items-center justify-center">
          <div className="text-center">
            <h1 className="text-4xl font-semibold text-white drop-shadow-sm">
              A.R.I.D.A
            </h1>
            <p className="mt-2 text-neutral-200">
              Your personal AI assistant — just start typing below.
            </p>
          </div>
        </div>
      )}

      {/* Input Box Section */}
      <div className={cn(
        "w-full max-w-3xl",
        !hasMessages ? "mb-[20vh]" : "p-4"
      )}>
        {/* Tools Row */}
        <div className="flex items-center gap-2 mb-2 px-1">
          {/* Model Selector */}
          <div className="relative">
            <Button
              variant="ghost"
              size="sm"
              className={cn(
                "h-7 px-2 text-xs gap-1 rounded-lg border transition-colors",
                modelMode === "reasoning"
                  ? "border-violet-500/50 bg-violet-500/10 text-violet-300"
                  : "border-neutral-700 bg-transparent text-neutral-400 hover:text-white hover:bg-white/5"
              )}
              onClick={() => setShowModelDropdown(!showModelDropdown)}
            >
              {modelMode === "reasoning" ? (
                <BrainIcon className="w-3 h-3" />
              ) : (
                <ZapIcon className="w-3 h-3" />
              )}
              <span>{modelMode === "reasoning" ? "Reasoning" : "Fast"}</span>
              <ChevronDownIcon className="w-3 h-3" />
            </Button>

            <AnimatePresence>
              {showModelDropdown && (
                <motion.div
                  initial={{ opacity: 0, y: -4 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -4 }}
                  className="absolute bottom-full left-0 mb-1 bg-neutral-900 border border-neutral-700 rounded-lg overflow-hidden z-50 shadow-xl"
                >
                  <button
                    className={cn(
                      "flex items-center gap-2 w-full px-3 py-2 text-xs text-left hover:bg-white/5 transition-colors",
                      modelMode === "fast" ? "text-violet-300" : "text-neutral-300"
                    )}
                    onClick={() => { setModelMode?.("fast"); setShowModelDropdown(false); }}
                  >
                    <ZapIcon className="w-3 h-3" />
                    Fast
                  </button>
                  <button
                    className={cn(
                      "flex items-center gap-2 w-full px-3 py-2 text-xs text-left hover:bg-white/5 transition-colors",
                      modelMode === "reasoning" ? "text-violet-300" : "text-neutral-300"
                    )}
                    onClick={() => { setModelMode?.("reasoning"); setShowModelDropdown(false); }}
                  >
                    <BrainIcon className="w-3 h-3" />
                    Reasoning
                  </button>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          <div className="w-px h-4 bg-neutral-700" />

          {/* Search Mode Toggles */}
          <Button
            variant="ghost"
            size="sm"
            className={cn(
              "h-7 px-2 text-xs gap-1 rounded-lg border transition-colors",
              searchMode === "search"
                ? "border-blue-500/50 bg-blue-500/10 text-blue-300"
                : "border-neutral-700 bg-transparent text-neutral-400 hover:text-white hover:bg-white/5"
            )}
            onClick={() => setSearchMode?.(searchMode === "search" ? "auto" : "search")}
          >
            <GlobeIcon className="w-3 h-3" />
            <span>Search</span>
          </Button>

          <Button
            variant="ghost"
            size="sm"
            className={cn(
              "h-7 px-2 text-xs gap-1 rounded-lg border transition-colors",
              searchMode === "deep_research"
                ? "border-amber-500/50 bg-amber-500/10 text-amber-300"
                : "border-neutral-700 bg-transparent text-neutral-400 hover:text-white hover:bg-white/5"
            )}
            onClick={() => setSearchMode?.(searchMode === "deep_research" ? "auto" : "deep_research")}
          >
            <FlaskConicalIcon className="w-3 h-3" />
            <span>Research</span>
          </Button>
        </div>

        {/* Input Box */}
        <div className="relative bg-black/60 backdrop-blur-md rounded-xl border border-neutral-700">
          <div className="flex items-end">
            {/* Left buttons */}
            <div className="flex items-center gap-1 pl-3 pb-3">
              <Button
                variant="ghost"
                size="sm"
                className="h-8 w-8 p-0 rounded-lg text-neutral-400 hover:text-white hover:bg-white/10"
                title="Attach file"
              >
                <PaperclipIcon className="w-4 h-4" />
              </Button>
              <Button
                variant="ghost"
                size="sm"
                className="h-8 w-8 p-0 rounded-lg text-neutral-400 hover:text-white hover:bg-white/10"
                title="Voice input"
              >
                <MicIcon className="w-4 h-4" />
              </Button>
            </div>

            {/* Textarea */}
            <Textarea
              ref={textareaRef}
              value={message}
              onChange={(e) => {
                setMessage(e.target.value);
                adjustHeight();
              }}
              onKeyDown={handleKeyDown}
              placeholder="Ask A.R.I.D.A anything..."
              className={cn(
                "flex-1 px-2 py-3 resize-none border-none",
                "bg-transparent text-white text-sm",
                "focus-visible:ring-0 focus-visible:ring-offset-0",
                "placeholder:text-neutral-400 min-h-[48px]"
              )}
              style={{ overflow: "hidden" }}
            />

            {/* Send / Stop button */}
            <div className="flex items-center gap-1 pr-3 pb-3">
              {isTyping ? (
                <Button
                  onClick={onStop}
                  className="flex items-center gap-1 px-3 py-2 rounded-lg bg-red-500/20 text-red-400 hover:bg-red-500/30 border border-red-500/30 transition-colors"
                >
                  <SquareIcon className="w-4 h-4" />
                  <span className="sr-only">Stop</span>
                </Button>
              ) : (
                <Button
                  onClick={handleSend}
                  disabled={!message.trim()}
                  className={cn(
                    "flex items-center gap-1 px-3 py-2 rounded-lg transition-colors",
                    message.trim()
                      ? "bg-white text-black hover:bg-neutral-200"
                      : "bg-neutral-700 text-neutral-400 cursor-not-allowed"
                  )}
                >
                  <ArrowUpIcon className="w-4 h-4" />
                  <span className="sr-only">Send</span>
                </Button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function TypingDots() {
  return (
    <div className="flex items-center ml-1">
      {[1, 2, 3].map((dot) => (
        <motion.div
          key={dot}
          className="w-1.5 h-1.5 bg-white/90 rounded-full mx-0.5"
          initial={{ opacity: 0.3 }}
          animate={{
            opacity: [0.3, 0.9, 0.3],
            scale: [0.85, 1.1, 0.85]
          }}
          transition={{
            duration: 1.2,
            repeat: Infinity,
            delay: dot * 0.15,
            ease: "easeInOut",
          }}
          style={{
            boxShadow: "0 0 4px rgba(255, 255, 255, 0.3)"
          }}
        />
      ))}
    </div>
  );
}
