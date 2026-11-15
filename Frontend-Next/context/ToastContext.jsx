'use client';

import React, { createContext, useContext, useState, useRef } from 'react';

const ToastContext = createContext(null);

export function ToastProvider({ children }) {
  const [toastMessage, setToastMessage] = useState(null);
  const timerRef = useRef(null);

  const showToast = (message) => {
    if (timerRef.current) clearTimeout(timerRef.current);
    setToastMessage(message);
    timerRef.current = setTimeout(() => {
      setToastMessage(null);
    }, 2600);
  };

  return (
    <ToastContext.Provider value={{ showToast, toastMessage }}>
      {children}
      {toastMessage && (
        <div id="ts" style={{ display: 'block' }}>
          {toastMessage}
        </div>
      )}
    </ToastContext.Provider>
  );
}

export function useToast() {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error('useToast must be used within a ToastProvider');
  }
  return context;
}
