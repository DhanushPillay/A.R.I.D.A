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
  CopyIcon,
  RotateCcwIcon,
  ThumbsUpIcon,
  ThumbsDownIcon,
  CheckIcon,
  ChevronDownIcon,
  ZapIcon,
  BrainIcon,
  GlobeIcon,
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

type ModelMode = "auto" | "fast" | "reasoning" | "coding" | "writing";

interface RuixenMoonChatProps {
  onSend?: (message: string) => Promise<string>;
  messages?: ChatMessage[];
  setMessages?: React.Dispatch<React.SetStateAction<ChatMessage[]>>;
  conversationId?: string | null;
  searching?: boolean;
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
  searching = false,
  modelMode = "auto",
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

  const inputSection = (
    <>
      {/* Tools Row */}
      <div className="flex items-center gap-2 mb-2 px-1">
        {/* Model Selector */}
        <div className="relative">
          <Button
            variant="ghost"
            size="sm"
            className={cn(
              "h-7 px-2 text-xs gap-1 rounded-lg border transition-colors",
              modelMode !== "auto"
                ? "border-violet-500/50 bg-violet-500/10 text-violet-300"
                : "border-neutral-700 bg-transparent text-neutral-400 hover:text-white hover:bg-white/5"
            )}
            onClick={() => setShowModelDropdown(!showModelDropdown)}
          >
            {modelMode === "reasoning" && <BrainIcon className="w-3 h-3" />}
            {modelMode === "coding" && <span className="text-xs">{"</>"}</span>}
            {modelMode === "writing" && <span className="text-xs">W</span>}
            {(modelMode === "fast" || modelMode === "auto") && <ZapIcon className="w-3 h-3" />}
            <span className="capitalize">{modelMode}</span>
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
                {([
                  { key: "auto" as const, icon: <ZapIcon className="w-3 h-3" />, label: "Auto", desc: "Picks best model" },
                  { key: "fast" as const, icon: <ZapIcon className="w-3 h-3" />, label: "Fast", desc: "Quick responses" },
                  { key: "reasoning" as const, icon: <BrainIcon className="w-3 h-3" />, label: "Reasoning", desc: "Deep thinking" },
                  { key: "coding" as const, icon: <span className="text-xs w-3 text-center">{"</>"}</span>, label: "Coding", desc: "Code expert" },
                  { key: "writing" as const, icon: <span className="text-xs w-3 text-center">W</span>, label: "Writing", desc: "Creative writing" },
                ]).map((opt) => (
                  <button
                    key={opt.key}
                    className={cn(
                      "flex items-center gap-2 w-full px-3 py-2 text-xs text-left hover:bg-white/5 transition-colors",
                      modelMode === opt.key ? "text-violet-300" : "text-neutral-300"
                    )}
                    onClick={() => { setModelMode?.(opt.key); setShowModelDropdown(false); }}
                  >
                    {opt.icon}
                    <div>
                      <div>{opt.label}</div>
                      <div className="text-[10px] text-neutral-500">{opt.desc}</div>
                    </div>
                  </button>
                ))}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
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
    </>
  );

  return (
    <div
      className="relative w-full h-screen flex flex-col items-center overflow-hidden"
    >
      {/* Animated background */}
      <motion.div
        className="fixed inset-0 bg-cover bg-center"
        style={{
          backgroundImage:
            "url('https://pub-940ccf6255b54fa799a9b01050e6c227.r2.dev/ruixen_moon_2.png')",
          backgroundAttachment: "fixed",
        }}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1.2, ease: "easeOut" }}
      />

      {/* Landing view - fixed overlay */}
      {!hasMessages && (
        <div className="fixed inset-0 z-10 flex flex-col items-center justify-center max-w-3xl mx-auto px-4">
          <motion.div
            className="text-center mb-8"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, ease: "easeOut" }}
          >
            <h1 className="text-4xl font-semibold text-white drop-shadow-sm">
              A.R.I.D.A
            </h1>
            <motion.p
              className="mt-2 text-neutral-200"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.6, delay: 0.2 }}
            >
              Your personal AI assistant — just start typing below.
            </motion.p>
          </motion.div>

          <motion.div
            className="w-full"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
          >
            {inputSection}
          </motion.div>
        </div>
      )}

      {/* Chat view */}
      {hasMessages && (
        <>
          <div className="relative z-10 w-full max-w-3xl flex-1 overflow-y-auto pt-24 pb-8 px-4">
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
                    {searching ? (
                      <>
                        <GlobeIcon className="w-3 h-3 text-blue-400 animate-spin" />
                        <span className="text-sm text-blue-400">Searching the web...</span>
                      </>
                    ) : (
                      <>
                        <span className="text-sm text-white/50">Thinking</span>
                        <TypingDots />
                      </>
                    )}
                  </div>
                </motion.div>
              )}

              <div ref={messagesEndRef} />
            </div>
          </div>

          <motion.div
            className="relative z-10 w-full max-w-3xl p-4"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            {inputSection}
          </motion.div>
        </>
      )}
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
