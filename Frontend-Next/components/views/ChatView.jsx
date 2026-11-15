'use client';

import React from 'react';
import CurieAssistantCockpit from '@/components/common/CurieAssistantCockpit';

export default function ChatView() {
  return (
    <div style={{ width: '100%', minHeight: 'calc(100vh - 70px)' }}>
      <CurieAssistantCockpit isModal={false} />
    </div>
  );
}
