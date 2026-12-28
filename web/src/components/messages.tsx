"use client";
import { createContext, useContext } from "react";
import { getMessages, type Messages } from "@/lib/messages";

const MessagesContext = createContext<Messages>(getMessages("en-GB"));
export function MessagesProvider({ messages, children }: { messages: Messages; children: React.ReactNode }) {
  return <MessagesContext.Provider value={messages}>{children}</MessagesContext.Provider>;
}
export function useMessages() { return useContext(MessagesContext); }
