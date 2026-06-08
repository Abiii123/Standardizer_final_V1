import re

def main():
    file_path = 'generate_index_html.py'
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Replace Lucide import in head
    content = content.replace(
        '  <!-- Lucide Icons -->\n  <script src="https://unpkg.com/lucide@latest"></script>',
        '  <!-- Inline SVG Icon Renderer (Lucide replaced to prevent DOM mutation crashes) -->'
    )

    # 2. Insert Icon React Component
    icon_component_code = """    // --- Hardcoded 496 Standard Services from Excel ---
    const STANDARD_SERVICES = __SERVICES_PLACEHOLDER__;

    // --- Reusable Inline SVG Icon Component (Eliminates Lucide & React DOM mismatch crashes) ---
    const Icon = ({ name, className = "w-5 h-5", ...props }) => {
      const icons = {
        "check-square": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <polyline points="9 11 12 14 22 4"></polyline>
            <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path>
          </svg>
        ),
        "database": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <ellipse cx="12" cy="5" rx="9" ry="3"></ellipse>
            <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path>
            <path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"></path>
          </svg>
        ),
        "rotate-ccw": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"></path>
            <polyline points="3 3 3 8 8 8"></polyline>
          </svg>
        ),
        "alert-triangle": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"></path>
            <line x1="12" y1="9" x2="12" y2="13"></line>
            <line x1="12" y1="17" x2="12.01" y2="17"></line>
          </svg>
        ),
        "alert-circle": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="12" y1="8" x2="12" y2="12"></line>
            <line x1="12" y1="16" x2="12.01" y2="16"></line>
          </svg>
        ),
        "info": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="12" y1="16" x2="12" y2="12"></line>
            <line x1="12" y1="8" x2="12.01" y2="8"></line>
          </svg>
        ),
        "check-circle": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
            <polyline points="22 4 12 14.01 9 11.01"></polyline>
          </svg>
        ),
        "x": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        ),
        "shield-check": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
            <polyline points="9 11 11 13 15 9"></polyline>
          </svg>
        ),
        "sliders": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <line x1="4" y1="21" x2="4" y2="14"></line>
            <line x1="4" y1="10" x2="4" y2="3"></line>
            <line x1="12" y1="21" x2="12" y2="12"></line>
            <line x1="12" y1="8" x2="12" y2="3"></line>
            <line x1="20" y1="21" x2="20" y2="16"></line>
            <line x1="20" y1="12" x2="20" y2="3"></line>
            <line x1="2" y1="14" x2="6" y2="14"></line>
            <line x1="10" y1="8" x2="14" y2="8"></line>
            <line x1="18" y1="16" x2="22" y2="16"></line>
          </svg>
        ),
        "play": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <polygon points="5 3 19 12 5 21 5 3"></polygon>
          </svg>
        ),
        "file-json": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"></path>
            <polyline points="14 2 14 8 20 8"></polyline>
            <path d="M10 12a1 1 0 0 0-1 1v1a1 1 0 0 1-1 1 1 1 0 0 1 1 1v1a1 1 0 0 0 1 1"></path>
            <path d="M14 12a1 1 0 0 1 1 1v1a1 1 0 0 0 1 1 1 1 0 0 0-1 1v1a1 1 0 0 1-1 1"></path>
          </svg>
        ),
        "copy": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
          </svg>
        ),
        "download": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="7 10 12 15 17 10"></polyline>
            <line x1="12" y1="15" x2="12" y2="3"></line>
          </svg>
        ),
        "search": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <circle cx="11" cy="11" r="8"></circle>
            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
          </svg>
        ),
        "x-circle": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="15" y1="9" x2="9" y2="15"></line>
            <line x1="9" y1="9" x2="15" y2="15"></line>
          </svg>
        )
      };
      return icons[name] || null;
    };"""
    
    content = content.replace(
        '    // --- Hardcoded 496 Standard Services from Excel ---\n    const STANDARD_SERVICES = __SERVICES_PLACEHOLDER__;',
        icon_component_code
    )

    # 3. Remove the useEffect render Lucide block
    lucide_use_effect = """      // Render Lucide Icons
      useEffect(() => {
        if (window.lucide) {
          try {
            window.lucide.createIcons();
          } catch (e) {
            console.error("Lucide icon rendering error caught: ", e);
          }
        }
      }, [alertMsg, jsonParsedData, matchResults]);"""

    content = content.replace(lucide_use_effect, "      // Inline SVG Icons rendered natively. No Lucide side effects.")

    # 4. Replace simple data-lucide HTML tags
    # Header icons
    content = content.replace(
        '<i data-lucide="check-square" className="text-white w-6 h-6"></i>',
        '<Icon name="check-square" className="text-white w-6 h-6" />'
    )
    content = content.replace(
        '<i data-lucide="database" className="w-3.5 h-3.5"></i>',
        '<Icon name="database" className="w-3.5 h-3.5" />'
    )
    content = content.replace(
        '<i data-lucide="rotate-ccw" className="w-3.5 h-3.5"></i>',
        '<Icon name="rotate-ccw" className="w-3.5 h-3.5" />'
    )

    # Alert bar conditional icons
    alert_i_tag = """                  <i data-lucide={
                    alertMsg.type === 'error' ? 'alert-triangle' : 
                    alertMsg.type === 'warning' ? 'alert-circle' :
                    alertMsg.type === 'info' ? 'info' :
                    'check-circle'
                  } className="w-5 h-5 mr-3 flex-shrink-0"></i>"""
    alert_icon_tag = """                  <Icon name={
                    alertMsg.type === 'error' ? 'alert-triangle' : 
                    alertMsg.type === 'warning' ? 'alert-circle' :
                    alertMsg.type === 'info' ? 'info' :
                    'check-circle'
                  } className="w-5 h-5 mr-3 flex-shrink-0" />"""
    
    content = content.replace(alert_i_tag, alert_icon_tag)

    content = content.replace(
        '<i data-lucide="x" className="w-4 h-4"></i>',
        '<Icon name="x" className="w-4 h-4" />'
    )

    # Warning banner 200+
    content = content.replace(
        '<i data-lucide="shield-check" className="w-8 h-8"></i>',
        '<Icon name="shield-check" className="w-8 h-8" />'
    )

    # Controls sliders & play
    content = content.replace(
        '<i data-lucide="sliders" className="w-4 h-4 text-teal-400"></i>',
        '<Icon name="sliders" className="w-4 h-4 text-teal-400" />'
    )
    content = content.replace(
        '<i data-lucide="play" className="w-4 h-4 fill-current"></i>',
        '<Icon name="play" className="w-4 h-4 fill-current" />'
    )

    # Box 1 drag area and errors
    content = content.replace(
        '<i data-lucide="file-json" className="w-4 h-4 text-teal-400"></i>',
        '<Icon name="file-json" className="w-4 h-4 text-teal-400" />'
    )
    content = content.replace(
        '<i data-lucide="alert-circle" className="w-3.5 h-3.5 flex-shrink-0 mt-0.5"></i>',
        '<Icon name="alert-circle" className="w-3.5 h-3.5 flex-shrink-0 mt-0.5" />'
    )

    # Box 2 copy, download & placeholder
    content = content.replace(
        '<i data-lucide="copy" className="w-3 h-3"></i>',
        '<Icon name="copy" className="w-3 h-3" />'
    )
    content = content.replace(
        '<i data-lucide="download" className="w-3 h-3"></i>',
        '<Icon name="download" className="w-3 h-3" />'
    )
    content = content.replace(
        '<i data-lucide="file-json" className="w-8 h-8 mb-2 opacity-30"></i>',
        '<Icon name="file-json" className="w-8 h-8 mb-2 opacity-30" />'
    )

    # Box 3 search, row check, row duplicate & placeholder
    content = content.replace(
        '<i data-lucide="search" className="w-3.5 h-3.5"></i>',
        '<Icon name="search" className="w-3.5 h-3.5" />'
    )
    content = content.replace(
        '<i data-lucide="check-square" className="w-3 h-3 text-teal-400 flex-shrink-0"></i>',
        '<Icon name="check-square" className="w-3 h-3 text-teal-400 flex-shrink-0" />'
    )
    content = content.replace(
        '<i data-lucide="alert-triangle" className="w-2.5 h-2.5"></i>',
        '<Icon name="alert-triangle" className="w-2.5 h-2.5" />'
    )
    content = content.replace(
        '<i data-lucide="shield-check" className="w-8 h-8 mb-2 opacity-30"></i>',
        '<Icon name="shield-check" className="w-8 h-8 mb-2 opacity-30" />'
    )

    # Box 4 placeholder & search
    content = content.replace(
        '<i data-lucide="x-circle" className="w-8 h-8 mb-2 opacity-30"></i>',
        '<Icon name="x-circle" className="w-8 h-8 mb-2 opacity-30" />'
    )

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
    print("SUCCESSFULLY PATCHED generate_index_html.py TO USE INLINE SVG ICON COMPONENT!")

if __name__ == '__main__':
    main()
