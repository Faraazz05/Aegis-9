/**
 * Base Layout Component
 * Global layout wrapper for all pages
 * Includes navbar, footer, and socket initialization
 */

import { useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import Navbar from '@/components/Navbar';
import Footer from '@/components/Footer';
import { io } from 'socket.io-client';
import { config } from '@/config/config';

export default function BaseLayout() {
  useEffect(() => {
    // Connect to Flask backend via Socket.IO
    const socket = io(config.socket.socket.url, {
      transports: ['websocket'],
      reconnection: true,
    });

    socket.on('connect', () => {
      console.log('[AEGIS-9] Socket connected:', socket.id);
    });

    socket.on('disconnect', () => {
      console.log('[AEGIS-9] Socket disconnected');
    });

    socket.on('connect_error', (err) => {
      console.error('[AEGIS-9] Socket connection error:', err.message);
    });

    // Example: Listen for a custom event from backend
    socket.on('server_message', (data) => {
      console.log('[AEGIS-9] Message from server:', data);
    });

    return () => {
      socket.disconnect();
      console.log('[AEGIS-9] Socket disconnected on unmount');
    };
  }, []);

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />

      <main className="flex-1 container mx-auto px-6 py-8">
        <Outlet />
      </main>

      <Footer />

      {/* TODO: Add IBM Orchestrate chat embed here */}
      {/* TODO: Add global audio context for sound system */}
    </div>
  );
}