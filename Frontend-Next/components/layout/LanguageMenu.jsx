'use client';

import React, { useEffect, useRef } from 'react';
import { useI18n } from '@/context/I18nContext';

export default function LanguageMenu() {
  const { lang, setLang, isMenuOpen, closeMenu, anchorRect, languages, t } = useI18n();
  const menuRef = useRef(null);

  useEffect(() => {
    const handleDocumentClick = (e) => {
      if (
        isMenuOpen &&
        menuRef.current &&
        !menuRef.current.contains(e.target) &&
        !e.target.closest('.lg-trg')
      ) {
        closeMenu();
      }
    };

    const handleKeyDown = (e) => {
      if (e.key === 'Escape' && isMenuOpen) {
        closeMenu();
      }
    };

    const handleResize = () => {
      if (isMenuOpen) closeMenu();
    };

    document.addEventListener('click', handleDocumentClick);
    document.addEventListener('keydown', handleKeyDown);
    window.addEventListener('resize', handleResize);

    return () => {
      document.removeEventListener('click', handleDocumentClick);
      document.removeEventListener('keydown', handleKeyDown);
      window.removeEventListener('resize', handleResize);
    };
  }, [isMenuOpen, closeMenu]);

  if (!isMenuOpen) return null;

  let style = {};
  if (anchorRect && typeof window !== 'undefined') {
    style = {
      top: Math.round(anchorRect.bottom + 8) + 'px',
      right: Math.max(8, Math.round(window.innerWidth - anchorRect.right - 4)) + 'px',
      display: 'block',
      maxHeight: 'min(420px, calc(100vh - ' + (anchorRect.bottom + 20) + 'px))',
      overflowY: 'auto',
      minWidth: '240px',
    };
  } else {
    style = {
      top: '60px',
      right: '20px',
      display: 'block',
      maxHeight: '80vh',
      overflowY: 'auto',
      minWidth: '240px',
    };
  }

  const list = languages || [];

  return (
    <div ref={menuRef} className="lgm fg-lang-menu-enhanced" role="menu" style={style}>
      <div className="fg-lang-header">
        <span className="fg-lang-header-title">{t('Idioma')} / Language</span>
        <span className="fg-lang-count">{list.length}</span>
      </div>
      <div className="fg-lang-list">
        {list.map((item) => {
          const isSelected = lang === item.code;
          return (
            <button
              key={item.code}
              type="button"
              role="menuitemradio"
              aria-checked={isSelected}
              data-l={item.code}
              className={`fg-lang-item ${isSelected ? 'on' : ''}`}
              onClick={() => {
                setLang(item.code);
                closeMenu();
              }}
            >
              <span className="fg-lang-flag">{item.flag}</span>
              <div className="fg-lang-info">
                <span className="fg-lang-name">{item.name}</span>
                <small className="fg-lang-agency">{item.agency}</small>
              </div>
              <b className="fg-lang-code">{item.short}</b>
              <i className="fg-lang-check" style={{ opacity: isSelected ? 1 : 0 }}>
                ✓
              </i>
            </button>
          );
        })}
      </div>
    </div>
  );
}
