"use client";

import { useEffect, useRef, useCallback, useTransition } from "react";
import { useState } from "react";
import { cn } from "@/lib/utils";
import {
    ImageIcon,
    MonitorIcon,
    SendIcon,
    XIcon,
    LoaderIcon,
    Sparkles,
    Command,
    MicIcon,
    MicOffIcon,
    SearchIcon,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import * as React from "react";
import { VoicePoweredOrb } from "./voice-powered-orb";

interface UseAutoResizeTextareaProps {
    minHeight: number;
    maxHeight?: number;
}

function useAutoResizeTextarea({
    minHeight,
    maxHeight,
}: UseAutoResizeTextareaProps) {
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
                Math.min(
                    textarea.scrollHeight,
                    maxHeight ?? Number.POSITIVE_INFINITY
                )
            );

            textarea.style.height = `${newHeight}px`;
        },
        [minHeight, maxHeight]
    );

    useEffect(() => {
        const textarea = textareaRef.current;
        if (textarea) {
            textarea.style.height = `${minHeight}px`;
        }
    }, [minHeight]);

    useEffect(() => {
        const handleResize = () => adjustHeight();
        window.addEventListener("resize", handleResize);
        return () => window.removeEventListener("resize", handleResize);
    }, [adjustHeight]);

    return { textareaRef, adjustHeight };
}

interface CommandSuggestion {
    icon: React.ReactNode;
    label: string;
    description: string;
    prefix: string;
}

interface ChatMessage {
    role: "user" | "assistant";
    content: string;
}

interface AnimatedAIChatProps {
    onSend?: (message: string) => Promise<string>;
}

interface TextareaProps
  extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  containerClassName?: string;
  showRing?: boolean;
}

const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className, containerClassName, showRing = true, ...props }, ref) => {
    const [isFocused, setIsFocused] = React.useState(false);
    
    return (
      <div className={cn(
        "relative",
        containerClassName
      )}>
        <textarea
          className={cn(
            "flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm",
            "transition-all duration-200 ease-in-out",
            "placeholder:text-muted-foreground",
            "disabled:cursor-not-allowed disabled:opacity-50",
            showRing ? "focus-visible:outline-none focus-visible:ring-0 focus-visible:ring-offset-0" : "",
            className
          )}
          ref={ref}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          {...props}
        />
        
        {showRing && isFocused && (
          <motion.span 
            className="absolute inset-0 rounded-md pointer-events-none ring-2 ring-offset-0 ring-violet-500/30"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.2 }}
          />
        )}
      </div>
    )
  }
)
Textarea.displayName = "Textarea"

export function AnimatedAIChat({ onSend }: AnimatedAIChatProps) {
    const [value, setValue] = useState("");
    const [isTyping, setIsTyping] = useState(false);
    const [messages, setMessages] = useState<ChatMessage[]>([]);
    const [showCommandPalette, setShowCommandPalette] = useState(false);
    const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });
    const [isMicActive, setIsMicActive] = useState(false);
    const [isTranscribing, setIsTranscribing] = useState(false);
    const mediaRecorderRef = useRef<MediaRecorder | null>(null);
    const audioChunksRef = useRef<Blob[]>([]);
    const { textareaRef, adjustHeight } = useAutoResizeTextarea({
        minHeight: 60,
        maxHeight: 200,
    });
    const [inputFocused, setInputFocused] = useState(false);
    const commandPaletteRef = useRef<HTMLDivElement>(null);
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const chatAreaRef = useRef<HTMLDivElement>(null);

    const commandSuggestions: CommandSuggestion[] = [
        { 
            icon: <ImageIcon className="w-4 h-4" />, 
            label: "Play", 
            description: "Play a song on YouTube", 
            prefix: "play" 
        },
        { 
            icon: <MonitorIcon className="w-4 h-4" />, 
            label: "Open", 
            description: "Open a website", 
            prefix: "open" 
        },
        { 
            icon: <Command className="w-4 h-4" />, 
            label: "Search", 
            description: "Search the web", 
            prefix: "search" 
        },
        { 
            icon: <SearchIcon className="w-4 h-4" />, 
            label: "Deep Research", 
            description: "Research a topic in depth", 
            prefix: "deep research" 
        },
    ];

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages, isTyping]);

    useEffect(() => {
        if (value.startsWith('/') && !value.includes(' ')) {
            setShowCommandPalette(true);
        } else {
            setShowCommandPalette(false);
        }
    }, [value]);

    useEffect(() => {
        const handleMouseMove = (e: MouseEvent) => {
            setMousePosition({ x: e.clientX, y: e.clientY });
        };

        window.addEventListener('mousemove', handleMouseMove);
        return () => {
            window.removeEventListener('mousemove', handleMouseMove);
        };
    }, []);

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            const target = event.target as Node;
            
            if (commandPaletteRef.current && 
                !commandPaletteRef.current.contains(target)) {
                setShowCommandPalette(false);
            }
        };

        document.addEventListener('mousedown', handleClickOutside);
        return () => {
            document.removeEventListener('mousedown', handleClickOutside);
        };
    }, []);

    const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
        if (showCommandPalette) {
            if (e.key === 'Escape') {
                e.preventDefault();
                setShowCommandPalette(false);
            }
        } else if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            if (value.trim() && !isTyping) {
                handleSendMessage();
            }
        }
    };

    const handleSendMessage = async () => {
        const text = value.trim();
        if (!text || isTyping) return;

        const userMsg: ChatMessage = { role: "user", content: text };
        setMessages(prev => [...prev, userMsg]);
        setValue("");
        adjustHeight(true);
        setIsTyping(true);

        try {
            if (onSend) {
                const response = await onSend(text);
                const assistantMsg: ChatMessage = { role: "assistant", content: response };
                setMessages(prev => [...prev, assistantMsg]);
            }
        } catch {
            const errorMsg: ChatMessage = { role: "assistant", content: "Hmm, something went wrong. Is the backend running?" };
            setMessages(prev => [...prev, errorMsg]);
        } finally {
            setIsTyping(false);
        }
    };

    const selectCommandSuggestion = (index: number) => {
        const selectedCommand = commandSuggestions[index];
        if (selectedCommand.prefix === "deep research") {
            window.open("https://www.perplexity.ai", "_blank");
            setShowCommandPalette(false);
            return;
        }
        setValue(selectedCommand.prefix + ' ');
        setShowCommandPalette(false);
    };

    const startMic = async () => {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            const mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
            audioChunksRef.current = [];

            mediaRecorder.ondataavailable = (e) => {
                if (e.data.size > 0) {
                    audioChunksRef.current.push(e.data);
                }
            };

            mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(audioChunksRef.current, { type: "audio/webm" });
                stream.getTracks().forEach(t => t.stop());

                setIsTranscribing(true);
                try {
                    const formData = new FormData();
                    formData.append("file", audioBlob, "recording.webm");

                    const res = await fetch("/api/transcribe", {
                        method: "POST",
                        body: formData,
                    });
                    const data = await res.json();
                    if (data.text) {
                        setValue(prev => prev + data.text);
                        adjustHeight();
                    }
                } catch {
                    console.error("Transcription failed");
                } finally {
                    setIsTranscribing(false);
                }
            };

            mediaRecorderRef.current = mediaRecorder;
            mediaRecorder.start();
            setIsMicActive(true);
        } catch (err) {
            console.error("Microphone access denied:", err);
        }
    };

    const stopMic = () => {
        if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
            mediaRecorderRef.current.stop();
        }
        setIsMicActive(false);
    };

    const toggleMic = () => {
        if (isMicActive) {
            stopMic();
        } else {
            startMic();
        }
    };

    const hasMessages = messages.length > 0;

    return (
        <>
            {/* Voice Orb Overlay */}
            <AnimatePresence>
                {isMicActive && (
                    <motion.div
                        className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm"
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                    >
                        <div className="w-64 h-64">
                            <VoicePoweredOrb
                                className="w-full h-full"
                                hue={270}
                                enableVoiceControl={true}
                                voiceSensitivity={1.5}
                            />
                        </div>
                        <motion.button
                            onClick={stopMic}
                            className="absolute bottom-12 p-4 rounded-full bg-white/10 hover:bg-white/20 transition-colors"
                            whileHover={{ scale: 1.1 }}
                            whileTap={{ scale: 0.95 }}
                        >
                            <MicOffIcon className="w-6 h-6 text-white" />
                        </motion.button>
                        {isTranscribing && (
                            <motion.div
                                className="absolute bottom-28 text-sm text-white/60"
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                            >
                                Transcribing...
                            </motion.div>
                        )}
                    </motion.div>
                )}
            </AnimatePresence>

            <div className="flex flex-col w-full items-center bg-transparent text-white relative overflow-hidden h-full">
                {/* Background orbs */}
                <div className="absolute inset-0 w-full h-full overflow-hidden pointer-events-none">
                    <div className="absolute top-0 left-1/4 w-96 h-96 bg-violet-500/10 rounded-full mix-blend-normal filter blur-[128px] animate-pulse" />
                    <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-indigo-500/10 rounded-full mix-blend-normal filter blur-[128px] animate-pulse delay-700" />
                    <div className="absolute top-1/4 right-1/3 w-64 h-64 bg-fuchsia-500/10 rounded-full mix-blend-normal filter blur-[96px] animate-pulse delay-1000" />
                </div>

                {/* Content area */}
                <div className="w-full max-w-2xl mx-auto relative flex flex-col h-full z-10">
                    {/* Header - only show when no messages */}
                    {!hasMessages && (
                        <motion.div 
                            className="text-center space-y-3 pt-[15vh] mb-8 flex-shrink-0"
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.6, ease: "easeOut" }}
                        >
                            <motion.div
                                initial={{ opacity: 0, y: 10 }}
                                animate={{ opacity: 1, y: 0 }}
                                transition={{ delay: 0.2, duration: 0.5 }}
                                className="inline-block"
                            >
                                <h1 className="text-3xl font-medium tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-white/90 to-white/40 pb-1">
                                    How can I help today?
                                </h1>
                                <motion.div 
                                    className="h-px bg-gradient-to-r from-transparent via-white/20 to-transparent"
                                    initial={{ width: 0, opacity: 0 }}
                                    animate={{ width: "100%", opacity: 1 }}
                                    transition={{ delay: 0.5, duration: 0.8 }}
                                />
                            </motion.div>
                            <motion.p 
                                className="text-sm text-white/40"
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                transition={{ delay: 0.3 }}
                            >
                                Type a command or ask a question
                            </motion.p>
                        </motion.div>
                    )}

                    {/* Chat messages area */}
                    {hasMessages && (
                        <div 
                            ref={chatAreaRef}
                            className="flex-1 overflow-y-auto px-4 pt-4 pb-4 space-y-4"
                            style={{ minHeight: 0 }}
                        >
                            <AnimatePresence>
                                {messages.map((msg, i) => (
                                    <motion.div
                                        key={i}
                                        className={cn(
                                            "flex gap-3",
                                            msg.role === "user" ? "justify-end" : "justify-start"
                                        )}
                                        initial={{ opacity: 0, y: 10 }}
                                        animate={{ opacity: 1, y: 0 }}
                                        transition={{ duration: 0.3 }}
                                    >
                                        {msg.role === "assistant" && (
                                            <div className="w-7 h-7 rounded-lg bg-violet-500/15 flex items-center justify-center flex-shrink-0 mt-1">
                                                <span className="text-xs font-semibold text-violet-400">A</span>
                                            </div>
                                        )}
                                        <div className={cn(
                                            "max-w-[80%] px-4 py-3 rounded-2xl text-sm leading-relaxed",
                                            msg.role === "user"
                                                ? "bg-white/[0.06] border border-white/[0.07] text-white/90"
                                                : "bg-white/[0.03] border border-white/[0.05] text-white/70"
                                        )}>
                                            {msg.content}
                                        </div>
                                        {msg.role === "user" && (
                                            <div className="w-7 h-7 rounded-lg bg-cyan-500/15 flex items-center justify-center flex-shrink-0 mt-1">
                                                <span className="text-xs font-semibold text-cyan-400">U</span>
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
                                    <div className="w-7 h-7 rounded-lg bg-violet-500/15 flex items-center justify-center flex-shrink-0 mt-1">
                                        <span className="text-xs font-semibold text-violet-400">A</span>
                                    </div>
                                    <div className="bg-white/[0.03] border border-white/[0.05] rounded-2xl px-4 py-3 flex items-center gap-2">
                                        <span className="text-sm text-white/50">Thinking</span>
                                        <TypingDots />
                                    </div>
                                </motion.div>
                            )}

                            <div ref={messagesEndRef} />
                        </div>
                    )}

                    {/* Input area */}
                    <div className={cn(
                        "flex-shrink-0",
                        !hasMessages ? "mt-auto pb-8" : "p-4"
                    )}>
                        {!hasMessages ? (
                            /* Centered input when no messages */
                            <motion.div 
                                className="relative backdrop-blur-2xl bg-white/[0.02] rounded-2xl border border-white/[0.05] shadow-2xl"
                                initial={{ scale: 0.98 }}
                                animate={{ scale: 1 }}
                                transition={{ delay: 0.1 }}
                            >
                                <AnimatePresence>
                                    {showCommandPalette && (
                                        <motion.div 
                                            ref={commandPaletteRef}
                                            className="absolute left-4 right-4 bottom-full mb-2 backdrop-blur-xl bg-black/90 rounded-lg z-50 shadow-lg border border-white/10 overflow-hidden"
                                            initial={{ opacity: 0, y: 5 }}
                                            animate={{ opacity: 1, y: 0 }}
                                            exit={{ opacity: 0, y: 5 }}
                                            transition={{ duration: 0.15 }}
                                        >
                                            <div className="py-1 bg-black/95">
                                                {commandSuggestions.map((suggestion, index) => (
                                                    <motion.div
                                                        key={suggestion.prefix}
                                                        className="flex items-center gap-2 px-3 py-2 text-xs transition-colors cursor-pointer text-white/70 hover:bg-white/5"
                                                        onClick={() => selectCommandSuggestion(index)}
                                                        initial={{ opacity: 0 }}
                                                        animate={{ opacity: 1 }}
                                                        transition={{ delay: index * 0.03 }}
                                                    >
                                                        <div className="w-5 h-5 flex items-center justify-center text-white/60">
                                                            {suggestion.icon}
                                                        </div>
                                                        <div className="font-medium">{suggestion.label}</div>
                                                        <div className="text-white/40 text-xs ml-1">
                                                            {suggestion.prefix}
                                                        </div>
                                                    </motion.div>
                                                ))}
                                            </div>
                                        </motion.div>
                                    )}
                                </AnimatePresence>

                                <div className="p-4">
                                    <Textarea
                                        ref={textareaRef}
                                        value={value}
                                        onChange={(e) => {
                                            setValue(e.target.value);
                                            adjustHeight();
                                        }}
                                        onKeyDown={handleKeyDown}
                                        onFocus={() => setInputFocused(true)}
                                        onBlur={() => setInputFocused(false)}
                                        placeholder="Ask A.R.I.D.A anything..."
                                        containerClassName="w-full"
                                        className={cn(
                                            "w-full px-4 py-3",
                                            "resize-none",
                                            "bg-transparent",
                                            "border-none",
                                            "text-white/90 text-sm",
                                            "focus:outline-none",
                                            "placeholder:text-white/20",
                                            "min-h-[60px]"
                                        )}
                                        style={{ overflow: "hidden" }}
                                        showRing={false}
                                    />
                                </div>

                                <div className="p-4 border-t border-white/[0.05] flex items-center justify-between gap-4">
                                    <div className="flex items-center gap-3">
                                        <motion.button
                                            type="button"
                                            onClick={toggleMic}
                                            whileTap={{ scale: 0.94 }}
                                            className={cn(
                                                "p-2 rounded-lg transition-colors relative group",
                                                isMicActive
                                                    ? "text-red-400 hover:text-red-300"
                                                    : "text-white/40 hover:text-white/90"
                                            )}
                                        >
                                            {isMicActive ? (
                                                <MicOffIcon className="w-4 h-4" />
                                            ) : (
                                                <MicIcon className="w-4 h-4" />
                                            )}
                                            <motion.span
                                                className="absolute inset-0 bg-white/[0.05] rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"
                                                layoutId="button-highlight"
                                            />
                                        </motion.button>
                                    </div>
                                    
                                    <motion.button
                                        type="button"
                                        onClick={handleSendMessage}
                                        whileHover={{ scale: 1.01 }}
                                        whileTap={{ scale: 0.98 }}
                                        disabled={isTyping || !value.trim()}
                                        className={cn(
                                            "px-4 py-2 rounded-lg text-sm font-medium transition-all",
                                            "flex items-center gap-2",
                                            value.trim()
                                                ? "bg-white text-[#0A0A0B] shadow-lg shadow-white/10"
                                                : "bg-white/[0.05] text-white/40"
                                        )}
                                    >
                                        {isTyping ? (
                                            <LoaderIcon className="w-4 h-4 animate-[spin_2s_linear_infinite]" />
                                        ) : (
                                            <SendIcon className="w-4 h-4" />
                                        )}
                                        <span>Send</span>
                                    </motion.button>
                                </div>
                            </motion.div>
                        ) : (
                            /* Compact input when showing messages */
                            <div className="relative backdrop-blur-2xl bg-white/[0.02] rounded-2xl border border-white/[0.05] shadow-2xl">
                                <div className="p-3">
                                    <Textarea
                                        ref={textareaRef}
                                        value={value}
                                        onChange={(e) => {
                                            setValue(e.target.value);
                                            adjustHeight();
                                        }}
                                        onKeyDown={handleKeyDown}
                                        onFocus={() => setInputFocused(true)}
                                        onBlur={() => setInputFocused(false)}
                                        placeholder="Ask A.R.I.D.A anything..."
                                        containerClassName="w-full"
                                        className={cn(
                                            "w-full px-4 py-2",
                                            "resize-none",
                                            "bg-transparent",
                                            "border-none",
                                            "text-white/90 text-sm",
                                            "focus:outline-none",
                                            "placeholder:text-white/20",
                                            "min-h-[40px]"
                                        )}
                                        style={{ overflow: "hidden" }}
                                        showRing={false}
                                    />
                                </div>
                                <div className="px-3 pb-3 flex items-center justify-between">
                                    <button
                                        type="button"
                                        onClick={toggleMic}
                                        className={cn(
                                            "p-1.5 rounded-lg transition-colors",
                                            isMicActive
                                                ? "text-red-400 hover:text-red-300"
                                                : "text-white/40 hover:text-white/90"
                                        )}
                                    >
                                        {isMicActive ? (
                                            <MicOffIcon className="w-4 h-4" />
                                        ) : (
                                            <MicIcon className="w-4 h-4" />
                                        )}
                                    </button>
                                    <motion.button
                                        type="button"
                                        onClick={handleSendMessage}
                                        whileHover={{ scale: 1.05 }}
                                        whileTap={{ scale: 0.95 }}
                                        disabled={isTyping || !value.trim()}
                                        className={cn(
                                            "p-2 rounded-lg transition-all",
                                            value.trim()
                                                ? "bg-white text-[#0A0A0B]"
                                                : "bg-white/[0.05] text-white/40"
                                        )}
                                    >
                                        {isTyping ? (
                                            <LoaderIcon className="w-4 h-4 animate-[spin_2s_linear_infinite]" />
                                        ) : (
                                            <SendIcon className="w-4 h-4" />
                                        )}
                                    </motion.button>
                                </div>
                            </div>
                        )}

                        {/* Quick action pills - only show when no messages */}
                        {!hasMessages && (
                            <div className="flex flex-wrap items-center justify-center gap-2 mt-6">
                                {commandSuggestions.map((suggestion, index) => (
                                    <motion.button
                                        key={suggestion.prefix}
                                        onClick={() => selectCommandSuggestion(index)}
                                        className="flex items-center gap-2 px-3 py-2 bg-white/[0.02] hover:bg-white/[0.05] rounded-lg text-sm text-white/60 hover:text-white/90 transition-all relative group"
                                        initial={{ opacity: 0, y: 10 }}
                                        animate={{ opacity: 1, y: 0 }}
                                        transition={{ delay: index * 0.1 }}
                                    >
                                        {suggestion.icon}
                                        <span>{suggestion.label}</span>
                                    </motion.button>
                                ))}
                            </div>
                        )}
                    </div>
                </div>

                {/* Mouse follow glow */}
                {inputFocused && (
                    <motion.div 
                        className="fixed w-[50rem] h-[50rem] rounded-full pointer-events-none z-0 opacity-[0.02] bg-gradient-to-r from-violet-500 via-fuchsia-500 to-indigo-500 blur-[96px]"
                        animate={{
                            x: mousePosition.x - 400,
                            y: mousePosition.y - 400,
                        }}
                        transition={{
                            type: "spring",
                            damping: 25,
                            stiffness: 150,
                            mass: 0.5,
                        }}
                    />
                )}
            </div>
        </>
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
