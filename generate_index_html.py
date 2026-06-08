import openpyxl
import json
import os
import csv

# Helper to find paths
def get_path(filename, is_dir=False):
    # 1. Check local directory
    if os.path.exists(filename):
        return filename
    # 2. Check Downloads directory
    downloads_path = os.path.join(r"C:\Users\abish\OneDrive\Downloads", filename)
    if os.path.exists(downloads_path):
        return downloads_path
    # 3. Check Downloads/csv_exports directory
    if not is_dir:
        exports_path = os.path.join(r"C:\Users\abish\OneDrive\Downloads\csv_exports", filename)
        if os.path.exists(exports_path):
            return exports_path
    return filename

def main():
    std_csv_path = get_path('Standard Service Names and SLA.csv')
    if not os.path.exists(std_csv_path):
        print(f"Standard Service Names CSV file not found at {std_csv_path}")
        return

    # Mappings from property file names to standard columns in the CSV
    PROPERTY_MAPPING = {
        "Acacia Palms": "Acacia",
        "Alibaug": "Alibaug",
        "Arookutty": "Arookooty",
        "Assonora": "Assonora",
        "Asthamudi": "Ashtamudi",
        "Bharathpur": "Bharatpur",
        "Binsar": "Binsar",
        "Chambers Mahabaleshwar": "Chambers",
        "Cherai Beach": "Cherai",
        "Chumbi": "Chumbi",
        "Danish Villa": "DV",
        "Derby Green": "DGO",
        "Dharmashala": "Dharamshala",
        "Dindi": "Dindi",
        "Dwarka": "Dwarka",
        "Emerald Palms": "Emerald Palms",
        "Gangtok": "Gangtok",
        "Gir": "Gir",
        "Hatgad": "Hatgad",
        "Jaisalmer": "Jaisalmer",
        "Janjheli": "Janjehli",
        "Kanatal": "Kanattal",
        "Kandaghat": "Kandaghat",
        "Kanha": "Kanha",
        "Kensville": "Kensville",
        "Le vintuna Ranipool": "Le Vintuna",
        "Madikeri": "Madikeri",
        "Munnar": "Munnar",
        "Mussoorie": "Mussoorie",
        "Mysuru": "Mysuru",
        "Naldehra": "Naldehra",
        "Nature Resort Jaipur": "Nature",
        "Netrang": "Netrang",
        "Patkote": "Patkote",
        "Pavagadh": "Pavagadh",
        "Puducherry": "Pondy",
        "Rathambore": "Ranthambore",
        "SHerwood": "Sherwood",
        "Snow Peaks": "Snow Peaks",
        "Thekkady": "Thekkady",
        "Tungi": "Tungi",
        "Udaipur": "Udaipur",
        "Varca Beach": "Varca",
        "Virajpet": "Virajpet",
        "White Meadows Manali": "White Meadows",
        "jaipur": "Jaipur"
    }

    services_list = []
    services_sla_data = []
    property_names = []

    # 1. Read Standard Service Names and SLA.csv
    with open(std_csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header_row = next(reader)
        # Property names are from index 5 onwards
        property_names = [h.strip() for h in header_row[5:] if h]
        
        for row in reader:
            if not row or len(row) < 5:
                continue
            srv = row[1].strip()
            if not srv:
                continue
            if srv == "Show Shiner / Shoe Polish":
                srv = "Shoe Shiner / Shoe Polish"
                
            typ = row[2].strip() if row[2].strip() else "COMPLAINT"
            sla_val = row[3].strip() if row[3].strip() else ""
            dept = row[4].strip() if row[4].strip() else "ENGINEERING"
            
            services_list.append(srv)
            
            properties_sla = {}
            for idx, prop in enumerate(property_names):
                if 5 + idx < len(row):
                    properties_sla[prop] = row[5 + idx].strip()
                else:
                    properties_sla[prop] = ""
                    
            services_sla_data.append({
                "service": srv,
                "type": typ,
                "sla": sla_val,
                "department": dept,
                "properties": properties_sla
            })
            
    print(f"Loaded {len(services_list)} standard services and {len(property_names)} properties from CSV.")

    # 2. Write standard service names text file
    with open('standardservicenames_fixed.txt', 'w', encoding='utf-8') as f_out:
        f_out.write('\n'.join(services_list) + '\n')
    print("Successfully wrote standard services to standardservicenames_fixed.txt")

    # Write ServicesandSla.txt
    sla_headers = ["Services", "Type", "SLA (TAT)", "Department"] + property_names
    sla_lines = ["\t".join(sla_headers)]
    for s in services_sla_data:
        row_sla_vals = [s["properties"].get(prop, "") for prop in property_names]
        sla_row_parts = [s["service"], s["type"], s["sla"], s["department"]] + row_sla_vals
        sla_lines.append("\t".join(sla_row_parts))
        
    with open('ServicesandSla.txt', 'w', encoding='utf-8') as f_sla:
        f_sla.write('\n'.join(sla_lines) + '\n')
    print("Successfully wrote ServicesandSla.txt")

    # Save to unique_services.json for tracking
    with open('unique_services.json', 'w', encoding='utf-8') as json_out:
        json_out.write(json.dumps(services_list, indent=2))

    # 3. Parse and preload all 53 property CSV files
    csv_exports_dir = get_path('csv_exports', is_dir=True)
    property_csv_database = {}

    if os.path.exists(csv_exports_dir):
        for f_name in os.listdir(csv_exports_dir):
            if f_name.endswith('.csv'):
                prop_key = f_name[:-4] # e.g. "Acacia Palms"
                file_path = os.path.join(csv_exports_dir, f_name)
                
                try:
                    with open(file_path, 'r', encoding='utf-8-sig', errors='ignore') as prop_f:
                        reader = csv.reader(prop_f)
                        rows = list(reader)
                        
                        # Find the header row index (must contain service and department/type/sla)
                        header_idx = -1
                        for r_idx, row in enumerate(rows):
                            row_lower = [c.lower().strip() for c in row]
                            if any("service" in c for c in row_lower) and any("sla" in c for c in row_lower):
                                header_idx = r_idx
                                break
                        
                        if header_idx == -1:
                            header_idx = 0
                            
                        headers = [h.strip().lower() for h in rows[header_idx]]
                        
                        col_indices = {}
                        for h_name in ["service", "department", "type", "sla", "assigned to", "priority"]:
                            for h_idx, h in enumerate(headers):
                                if h_name == "service" and "service" in h:
                                    col_indices["service"] = h_idx
                                elif h_name == "department" and ("department" in h or "owner" in h or "dept" in h):
                                    col_indices["department"] = h_idx
                                elif h_name == "type" and "type" in h:
                                    col_indices["type"] = h_idx
                                elif h_name == "sla" and "sla" in h:
                                    col_indices["sla"] = h_idx
                                elif h_name == "assigned to" and "assigned" in h:
                                    col_indices["assigned to"] = h_idx
                                elif h_name == "priority" and "priority" in h:
                                    col_indices["priority"] = h_idx
                        
                        parsed_services = []
                        for row in rows[header_idx + 1:]:
                            if not row:
                                continue
                            
                            srv_idx = col_indices.get("service", 0)
                            if srv_idx >= len(row):
                                continue
                                
                            service_name = row[srv_idx].strip()
                            if not service_name:
                                continue
                                
                            dept_idx = col_indices.get("department", 1)
                            dept = row[dept_idx].strip() if dept_idx < len(row) else ""
                            
                            type_idx = col_indices.get("type", 2)
                            typ = row[type_idx].strip() if type_idx < len(row) else "COMPLAINT"
                            
                            sla_idx = col_indices.get("sla", 5)
                            sla = row[sla_idx].strip() if sla_idx < len(row) else ""
                            
                            assigned_idx = col_indices.get("assigned to", -1)
                            assigned = row[assigned_idx].strip() if (assigned_idx != -1 and assigned_idx < len(row)) else ""
                            
                            priority_idx = col_indices.get("priority", -1)
                            priority = row[priority_idx].strip() if (priority_idx != -1 and priority_idx < len(row)) else "Medium"
                            
                            parsed_services.append({
                                "service": service_name,
                                "department": dept,
                                "type": typ,
                                "sla": sla,
                                "assignedTo": assigned,
                                "priority": priority
                            })
                            
                        mapped_key = PROPERTY_MAPPING.get(prop_key, prop_key)
                        property_csv_database[mapped_key] = parsed_services
                except Exception as e:
                    print(f"Error parsing property CSV {f_name}: {e}")
        print(f"Preloaded {len(property_csv_database)} property CSV files.")
    else:
        print(f"csv_exports directory not found at {csv_exports_dir}")

    # Union of property names from Standard CSV and files in csv_exports
    all_properties_set = set(property_names)
    if os.path.exists(csv_exports_dir):
        for f_name in os.listdir(csv_exports_dir):
            if f_name.endswith('.csv'):
                prop_key = f_name[:-4]
                mapped_key = PROPERTY_MAPPING.get(prop_key, prop_key)
                all_properties_set.add(mapped_key)
    sorted_properties = sorted(list(all_properties_set))

    # Format standard services arrays for JS context
    services_js_array = json.dumps(services_list, indent=2)
    services_sla_js_array = json.dumps(services_sla_data, indent=2)
    property_names_js = json.dumps(sorted_properties, indent=2)
    property_csv_data_js = json.dumps(property_csv_database, indent=2)

    # 3. HTML Code template
    html_template = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HotelOps Services Master Matcher & Standardizer</title>
  
  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@300;400;500;600;700;800&family=Fira+Code:wght@400;500&display=swap" rel="stylesheet">
  
  <!-- React and ReactDOM -->
  <script src="https://cdn.jsdelivr.net/npm/react@18.2.0/umd/react.production.min.js" crossorigin></script>
  <script src="https://cdn.jsdelivr.net/npm/react-dom@18.2.0/umd/react-dom.production.min.js" crossorigin></script>
  
  <!-- Babel -->
  <script src="https://cdn.jsdelivr.net/npm/@babel/standalone@7.22.20/babel.min.js" crossorigin></script>
  
  <!-- TailwindCSS -->
  <script src="https://cdn.tailwindcss.com"></script>
  
  <!-- SheetJS for Excel Exports -->
  <script src="https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js" crossorigin></script>

  <!-- CDN Diagnostics & Asset Recovery Guard -->
  <script>
    window.addEventListener('DOMContentLoaded', () => {
      setTimeout(() => {
        const missing = [];
        if (typeof React === 'undefined') missing.push('React Core Library');
        if (typeof ReactDOM === 'undefined') missing.push('React DOM Library');
        if (typeof Babel === 'undefined') missing.push('Babel Standalone Compiler');
        if (typeof XLSX === 'undefined') missing.push('SheetJS Excel Exporter');
        
        if (missing.length > 0) {
          const rootDiv = document.getElementById('root');
          if (rootDiv) {
            rootDiv.innerHTML = `
              <div style="display: flex; align-items: center; justify-content: center; min-height: 100vh; background-color: #0b0f19; padding: 20px; font-family: system-ui, -apple-system, sans-serif;">
                <div style="max-width: 480px; width: 100%; background: rgba(17, 24, 39, 0.95); border: 1px solid rgba(239, 68, 68, 0.2); padding: 30px; border-radius: 16px; box-shadow: 0 20px 40px rgba(0,0,0,0.5); backdrop-filter: blur(10px);">
                  <div style="display: flex; align-items: center; gap: 12px; color: #f87171; margin-bottom: 16px;">
                    <svg style="width: 32px; height: 32px;" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/></svg>
                    <h2 style="font-size: 20px; font-weight: 800; color: #f1f5f9; margin: 0;">CDN Connection Failure</h2>
                  </div>
                  <p style="font-size: 14px; color: #94a3b8; margin: 0 0 20px 0; line-height: 1.6;">
                    The application failed to load key React & Babel libraries from JSDelivr's CDN. This typically indicates you are offline, or that your router/firewall is blocking CDN domains.
                  </p>
                  <div style="background: rgba(0, 0, 0, 0.4); padding: 16px; border-radius: 12px; margin-bottom: 20px; border: 1px solid rgba(255, 255, 255, 0.05); font-family: monospace; font-size: 12px; color: #fca5a5;">
                    <div style="font-weight: bold; color: #64748b; margin-bottom: 6px; text-transform: uppercase; font-size: 10px; letter-spacing: 0.05em;">Missing Libraries:</div>
                    ${missing.map(lib => `<div style="margin: 4px 0;">⚠️ ${lib}</div>`).join('')}
                  </div>
                  <div style="font-size: 12px; color: #64748b; line-height: 1.5; margin-bottom: 20px;">
                    💡 <strong>Quick Fixes:</strong> Verify your internet connection, confirm that JSDelivr domains aren't blocked, or refresh the page.
                  </div>
                  <button onclick="location.reload()" style="width: 100%; padding: 12px; background: #0d9488; color: #ffffff; border: none; font-weight: bold; font-size: 14px; border-radius: 10px; cursor: pointer; transition: background 0.2s; box-shadow: 0 4px 12px rgba(13, 148, 136, 0.2);">
                    Retry Reloading Application
                  </button>
                </div>
              </div>
            `;
          }
        }
      }, 2000);
    });
  </script>
  
  <!-- Inline SVG Icon Renderer (Lucide replaced to prevent DOM mutation crashes) -->

  <script>
    tailwind.config = {
      theme: {
        extend: {
          fontFamily: {
            sans: ['Inter', 'sans-serif'],
            display: ['Outfit', 'sans-serif'],
            mono: ['Fira Code', 'monospace']
          },
          colors: {
            brand: {
              50: '#f0fdfa',
              100: '#ccfbf1',
              400: '#2dd4bf',
              500: '#14b8a6',
              600: '#0d9488',
              700: '#0f766e',
              900: '#134e4a',
            },
            dark: {
              950: '#030712',
              900: '#0b0f19',
              800: '#131b2e',
              700: '#1e294b',
              600: '#334155',
            }
          },
          animation: {
            'pulse-subtle': 'pulseSubtle 2s infinite',
            'slide-up': 'slideUp 0.4s ease-out forwards',
          },
          keyframes: {
            pulseSubtle: {
              '0%, 100%': { opacity: '1', transform: 'scale(1)' },
              '50%': { opacity: '0.85', transform: 'scale(1.01)' }
            },
            slideUp: {
              '0%': { opacity: '0', transform: 'translateY(12px)' },
              '100%': { opacity: '1', transform: 'translateY(0)' }
            }
          }
        }
      }
    }
  </script>

  <style>
    body {
      background-color: #030712;
      color: #f8fafc;
      font-family: 'Inter', sans-serif;
    }
    
    .glass-panel {
      background: rgba(11, 15, 25, 0.75);
      backdrop-filter: blur(20px);
      -webkit-backdrop-filter: blur(20px);
      border: 1px solid rgba(255, 255, 255, 0.05);
      box-shadow: 0 10px 40px 0 rgba(0, 0, 0, 0.5);
    }

    .glass-card {
      background: rgba(30, 41, 75, 0.2);
      backdrop-filter: blur(10px);
      border: 1px solid rgba(255, 255, 255, 0.04);
    }
    
    .glass-input {
      background: rgba(3, 7, 18, 0.9);
      border: 1px solid rgba(255, 255, 255, 0.08);
      color: white;
      transition: all 0.25s ease;
    }

    .glass-input:focus {
      border-color: #14b8a6;
      box-shadow: 0 0 12px rgba(20, 184, 166, 0.25);
      outline: none;
    }

    .dropzone-active {
      border-color: #14b8a6;
      background: rgba(20, 184, 166, 0.05);
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }
    ::-webkit-scrollbar-track {
      background: #030712;
    }
    ::-webkit-scrollbar-thumb {
      background: #1e294b;
      border-radius: 9999px;
    }
    ::-webkit-scrollbar-thumb:hover {
      background: #334155;
    }
  </style>
  <script>
    window.addEventListener('error', function(event) {
      // Post error back to local python logging server
      fetch('http://localhost:8000/log-error', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          type: 'error',
          message: event.message,
          filename: event.filename,
          lineno: event.lineno,
          colno: event.colno,
          stack: event.error ? event.error.stack : 'No stack trace available'
        })
      }).catch(err => {});

      const errorDiv = document.createElement('div');
      errorDiv.style.position = 'fixed';
      errorDiv.style.top = '0';
      errorDiv.style.left = '0';
      errorDiv.style.width = '100vw';
      errorDiv.style.height = '100vh';
      errorDiv.style.backgroundColor = '#0b0f19';
      errorDiv.style.color = '#f8fafc';
      errorDiv.style.zIndex = '99999';
      errorDiv.style.padding = '40px';
      errorDiv.style.fontFamily = 'monospace';
      errorDiv.style.overflow = 'auto';
      errorDiv.innerHTML = `
        <div style="max-width: 800px; margin: 0 auto; background: rgba(30, 41, 75, 0.4); padding: 30px; border-radius: 12px; border: 1px solid rgba(239, 68, 68, 0.2); box-shadow: 0 10px 30px rgba(0,0,0,0.5);">
          <h1 style="color: #ef4444; font-size: 24px; margin-top: 0;">⚠️ Application Runtime Error</h1>
          <p style="color: #94a3b8; font-size: 14px;">The application encountered an unexpected error. Please share this information with support to fix it.</p>
          <hr style="border: 0; border-top: 1px solid rgba(255,255,255,0.1); margin: 20px 0;" />
          <h3 style="color: #f1f5f9; font-size: 16px; margin-bottom: 8px;">Error Message:</h3>
          <pre style="background: #030712; padding: 15px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.05); color: #f87171; white-space: pre-wrap; font-size: 13px;">${event.message}</pre>
          <h3 style="color: #f1f5f9; font-size: 16px; margin-top: 20px; margin-bottom: 8px;">Stack Trace:</h3>
          <pre style="background: #030712; padding: 15px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.05); color: #cbd5e1; white-space: pre-wrap; font-size: 12px; max-height: 300px; overflow: auto;">${event.error ? event.error.stack : 'No stack trace available'}</pre>
          <button onclick="location.reload()" style="margin-top: 20px; background: #14b8a6; color: white; border: none; padding: 10px 20px; border-radius: 6px; font-weight: bold; cursor: pointer; font-family: sans-serif; transition: background 0.2s;">Reload Application</button>
        </div>
      `;
      document.body.appendChild(errorDiv);
    });
    window.addEventListener('unhandledrejection', function(event) {
      // Post error back to local python logging server
      fetch('http://localhost:8000/log-error', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          type: 'unhandledrejection',
          message: event.reason ? (event.reason.message || String(event.reason)) : 'Unknown reason',
          stack: event.reason ? event.reason.stack : 'No stack trace available'
        })
      }).catch(err => {});

      const errorDiv = document.createElement('div');
      errorDiv.style.position = 'fixed';
      errorDiv.style.top = '0';
      errorDiv.style.left = '0';
      errorDiv.style.width = '100vw';
      errorDiv.style.height = '100vh';
      errorDiv.style.backgroundColor = '#0b0f19';
      errorDiv.style.color = '#f8fafc';
      errorDiv.style.zIndex = '99999';
      errorDiv.style.padding = '40px';
      errorDiv.style.fontFamily = 'monospace';
      errorDiv.style.overflow = 'auto';
      errorDiv.innerHTML = `
        <div style="max-width: 800px; margin: 0 auto; background: rgba(30, 41, 75, 0.4); padding: 30px; border-radius: 12px; border: 1px solid rgba(239, 68, 68, 0.2); box-shadow: 0 10px 30px rgba(0,0,0,0.5);">
          <h1 style="color: #ef4444; font-size: 24px; margin-top: 0;">⚠️ Unhandled Promise Rejection</h1>
          <p style="color: #94a3b8; font-size: 14px;">The application encountered an unexpected promise rejection.</p>
          <hr style="border: 0; border-top: 1px solid rgba(255,255,255,0.1); margin: 20px 0;" />
          <h3 style="color: #f1f5f9; font-size: 16px; margin-bottom: 8px;">Rejection Reason:</h3>
          <pre style="background: #030712; padding: 15px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.05); color: #f87171; white-space: pre-wrap; font-size: 13px;">${event.reason ? (event.reason.message || event.reason) : 'Unknown reason'}</pre>
          <button onclick="location.reload()" style="margin-top: 20px; background: #14b8a6; color: white; border: none; padding: 10px 20px; border-radius: 6px; font-weight: bold; cursor: pointer; font-family: sans-serif; transition: background 0.2s;">Reload Application</button>
        </div>
      `;
      document.body.appendChild(errorDiv);
    });
  </script>
</head>
<body class="antialiased min-h-screen flex flex-col font-sans">
  <div id="root" class="flex-grow flex flex-col"></div>

  <script type="text/babel">
    const { useState, useEffect, useRef, useMemo } = React;

    // --- Hardcoded 496 Standard Services from Excel ---
    const STANDARD_SERVICES = __SERVICES_PLACEHOLDER__;

    // --- Hardcoded 496 Standard Services with SLA details ---
    const STANDARD_SERVICES_SLA_DATA = __SERVICES_SLA_PLACEHOLDER__;

    // --- Dynamically loaded property names list ---
    const PROPERTY_NAMES = __PROPERTY_NAMES_PLACEHOLDER__;

    // --- Preloaded property CSV data database ---
    const PROPERTY_CSV_DATA = __PROPERTY_CSV_DATA_PLACEHOLDER__;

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
        ),
        "maximize": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <path d="M15 3h6v6"></path>
            <path d="M9 21H3v-6"></path>
            <line x1="21" y1="3" x2="14" y2="10"></line>
            <line x1="3" y1="21" x2="10" y2="14"></line>
          </svg>
        ),
        "minimize": (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className} {...props}>
            <path d="M4 14h6v6"></path>
            <path d="M20 10h-6V4"></path>
            <line x1="14" y1="10" x2="21" y2="3"></line>
            <line x1="10" y1="14" x2="3" y2="21"></line>
          </svg>
        )
      };
      return icons[name] || null;
    };

    // --- Fuzzy Matching Algorithms ---

    // 1. Levenshtein Distance
    function getLevenshtein(s1, s2) {
      if (s1 === s2) return 0;
      const len1 = s1.length;
      const len2 = s2.length;
      if (len1 === 0) return len2;
      if (len2 === 0) return len1;

      let prevRow = Array.from({ length: len2 + 1 }, (_, i) => i);
      let currRow = new Array(len2 + 1);

      for (let i = 1; i <= len1; i++) {
        currRow[0] = i;
        for (let j = 1; j <= len2; j++) {
          const cost = s1[i - 1] === s2[j - 1] ? 0 : 1;
          currRow[j] = Math.min(
            currRow[j - 1] + 1, // Insertion
            prevRow[j] + 1,     // Deletion
            prevRow[j - 1] + cost // Substitution
          );
        }
        prevRow = [...currRow];
      }
      return currRow[len2];
    }

    // Levenshtein Similarity Score (0.0 to 1.0)
    function getLevenshteinSimilarity(s1, s2) {
      const dist = getLevenshtein(s1, s2);
      const maxLen = Math.max(s1.length, s2.length);
      return maxLen === 0 ? 1.0 : 1.0 - dist / maxLen;
    }

    // 2. Jaro-Winkler Similarity
    function getJaroWinkler(s1, s2) {
      if (!s1 || !s2) return 0;
      s1 = s1.trim().toLowerCase();
      s2 = s2.trim().toLowerCase();
      if (s1 === s2) return 1.0;

      const len1 = s1.length;
      const len2 = s2.length;
      
      const matchWindow = Math.max(0, Math.floor(Math.max(len1, len2) / 2) - 1);
      const matches1 = new Array(len1).fill(false);
      const matches2 = new Array(len2).fill(false);

      let matches = 0;
      for (let i = 0; i < len1; i++) {
        const start = Math.max(0, i - matchWindow);
        const end = Math.min(len2 - 1, i + matchWindow);
        for (let j = start; j <= end; j++) {
          if (!matches2[j] && s1[i] === s2[j]) {
            matches1[i] = true;
            matches2[j] = true;
            matches++;
            break;
          }
        }
      }

      if (matches === 0) return 0.0;

      let transpositions = 0;
      let k = 0;
      for (let i = 0; i < len1; i++) {
        if (matches1[i]) {
          while (k < len2 && !matches2[k]) k++;
          if (k < len2 && s1[i] !== s2[k]) transpositions++;
          k++;
        }
      }

      const jaro = (matches / len1 + matches / len2 + (matches - transpositions / 2) / matches) / 3.0;
      
      // Winkler bonus
      let prefix = 0;
      const maxPrefix = Math.min(4, Math.min(len1, len2));
      for (let i = 0; i < maxPrefix; i++) {
        if (s1[i] === s2[i]) {
          prefix++;
        } else {
          break;
        }
      }

      return jaro + prefix * 0.1 * (1.0 - jaro);
    }

    // Category mismatch check to prevent cross-category false matches (e.g. AC -> Internet)
    function isCategoryMismatch(str1, str2) {
      const s1 = str1.toLowerCase();
      const s2 = str2.toLowerCase();

      const containsAny = (str, keywords) => keywords.some(kw => str.includes(kw));

      // 1. AC Keywords
      const acKws = ['ac', 'aircon', 'air-con', 'cooling', 'coolling'];
      const hasAc1 = containsAny(s1, acKws);
      const hasAc2 = containsAny(s2, acKws);
      if (hasAc1 !== hasAc2) return true;

      // 2. Internet/Wi-Fi Keywords
      const netKws = ['internet', 'wifi', 'wi-fi', 'network'];
      const hasNet1 = containsAny(s1, netKws);
      const hasNet2 = containsAny(s2, netKws);
      if (hasNet1 !== hasNet2) return true;

      // 3. TV Keywords
      const tvKws = ['tv', 'television'];
      const hasTv1 = containsAny(s1, tvKws);
      const hasTv2 = containsAny(s2, tvKws);
      if (hasTv1 !== hasTv2) return true;

      // 4. Fan Keywords
      const fanKws = ['fan'];
      const hasFan1 = containsAny(s1, fanKws);
      const hasFan2 = containsAny(s2, fanKws);
      if (hasFan1 !== hasFan2) return true;

      // 5. Telephone/Intercom Keywords
      const telKws = ['telephone', 'intercom', 'phone'];
      const hasTel1 = containsAny(s1, telKws);
      const hasTel2 = containsAny(s2, telKws);
      if (hasTel1 !== hasTel2) return true;

      // 6. Pest Keywords
      const pestKws = ['pest', 'insect', 'rodent', 'mosquito', 'bug'];
      const hasPest1 = containsAny(s1, pestKws);
      const hasPest2 = containsAny(s2, pestKws);
      if (hasPest1 !== hasPest2) return true;

      return false;
    }

    // Helper to stem words and remove common suffixes for standard services matching
    function stemWord(word) {
      let w = word.toLowerCase().trim();
      w = w.replace(/[^a-z0-9]/g, '');
      if (!w) return '';
      
      const mappings = {
        'cleaning': 'clean',
        'cleaner': 'clean',
        'cleans': 'clean',
        'polishing': 'polish',
        'polished': 'polish',
        'polishes': 'polish',
        'servicing': 'service',
        'serviced': 'service',
        'services': 'service',
        'repairing': 'repair',
        'repairs': 'repair',
        'repaired': 'repair',
        'installation': 'install',
        'installations': 'install',
        'installing': 'install',
        'maintenance': 'maintain',
        'maintaining': 'maintain',
        'clearance': 'clear',
        'clearing': 'clear',
        'replacing': 'replace',
        'replacement': 'replace',
        'replacements': 'replace',
        'delivery': 'deliver',
        'deliveries': 'deliver',
        'delivering': 'deliver',
        'requesting': 'request',
        'requested': 'request',
        'requests': 'request',
        'booking': 'book',
        'bookings': 'book',
        'booked': 'book',
        'assistance': 'assist',
        'assistant': 'assist',
        'complaints': 'complain',
        'complaint': 'complain',
        'complaining': 'complain',
        'reporting': 'report',
        'reports': 'report',
        'reported': 'report',
        'towels': 'towel',
        'bottles': 'bottle',
        'beds': 'bed',
        'pillows': 'pillow',
        'blankets': 'blanket'
      };
      
      if (mappings[w]) return mappings[w];
      
      if (w.endsWith('ies')) return w.slice(0, -3) + 'y';
      if (w.endsWith('s') && !w.endsWith('ss') && !w.endsWith('us') && !w.endsWith('as')) return w.slice(0, -1);
      if (w.endsWith('ing')) {
        let base = w.slice(0, -3);
        if (base.length > 3 && base[base.length - 1] === base[base.length - 2]) {
          base = base.slice(0, -1);
        }
        return base;
      }
      if (w.endsWith('ed')) return w.slice(0, -2);
      
      return w;
    }

    // Helper to parse, clean, and convert days/hours to minutes, and apply guest-request, 0, empty, ranges and N/A rules
    function parseAndConvertSla(slaValue, baseSlaValue) {
      const parseSingleVal = (valStr, isBaseVal) => {
        if (valStr === undefined || valStr === null) {
          return isBaseVal ? 20 : null;
        }
        
        let cleaned = valStr.toString().trim().toLowerCase();
        
        // Rule 6: If SLA is N/A
        if (cleaned === "n/a" || cleaned === "na" || cleaned === "n.a" || cleaned === "null" || cleaned === "undefined") {
          return "N/A";
        }
        
        // Rule 4: If SLA is Guest _req / guest_req / guest req / guest request / etc.
        if (cleaned.includes("guest") || cleaned.includes("req") || cleaned.includes("request")) {
          return null;
        }
        
        // Rule 1: If the SLA is 0
        if (cleaned === "0" || cleaned === "0.0") {
          return isBaseVal ? 20 : null;
        }
        
        if (cleaned === "") {
          return isBaseVal ? 20 : null;
        }
        
        // Rule 8 & 7: Range (e.g. 15-20 min, 20-25 min, 15 to 20 mins)
        const rangeMatch = cleaned.match(/^(\\d+(?:\\.\\d+)?)\\s*(?:-|to)\\s*(\\d+(?:\\.\\d+)?)\\s*(.*)$/);
        if (rangeMatch) {
          const upperNum = parseFloat(rangeMatch[2]);
          const remaining = rangeMatch[3].trim();
          
          if (remaining.includes("day") || remaining.startsWith("d")) {
            return Math.round(upperNum * 1440);
          } else if (remaining.includes("hour") || remaining.startsWith("h")) {
            return Math.round(upperNum * 60);
          } else {
            return Math.round(upperNum);
          }
        }
        
        // Rule 3: Days or Hours
        // Days conversion
        const dayMatch = cleaned.match(/^(\\d+(?:\\.\\d+)?)\\s*(?:d|day|days)$/);
        if (dayMatch) {
          return Math.round(parseFloat(dayMatch[1]) * 1440);
        }
        
        // Hours conversion
        const hourMatch = cleaned.match(/^(\\d+(?:\\.\\d+)?)\\s*(?:h|hr|hrs|hour|hours)$/);
        if (hourMatch) {
          return Math.round(parseFloat(hourMatch[1]) * 60);
        }
        
        // Minutes conversion
        const minMatch = cleaned.match(/^(\\d+(?:\\.\\d+)?)\\s*(?:m|min|mins|minute|minutes)$/);
        if (minMatch) {
          return Math.round(parseFloat(minMatch[1]));
        }
        
        // Pure number check
        if (/^\\d+(?:\\.\\d+)?$/.test(cleaned)) {
          const num = parseFloat(cleaned);
          if (num === 0) {
            return isBaseVal ? 20 : null;
          }
          return Math.round(num);
        }
        
        // Rule 5: If SLA is a string or word like FO, FNB, etc.
        return null;
      };

      const parsedProp = parseSingleVal(slaValue, false);
      const parsedBase = parseSingleVal(baseSlaValue, true);
      
      // Rule 6: If SLA is N/A
      if (parsedProp === "N/A") {
        return "N/A";
      }
      
      if (parsedProp !== null && parsedProp !== undefined && parsedProp > 0) {
        return parsedProp;
      }
      
      if (parsedBase === "N/A") {
        return 20; // fallback standard SLA
      }
      
      if (parsedBase !== null && parsedBase !== undefined && parsedBase > 0) {
        return parsedBase;
      }
      
      return 20; // Absolute fallback (upper bound of 15-20 min)
    }

    // Similarity checker to find same service names with 1-2 extra words
    function checkServiceSimilarity(name1, name2) {
      if (!name1 || !name2) return null;
      
      const tokens1 = name1.toLowerCase().replace(/[^a-z0-9\\s]/g, ' ').split(/\\s+/).filter(Boolean);
      const tokens2 = name2.toLowerCase().replace(/[^a-z0-9\\s]/g, ' ').split(/\\s+/).filter(Boolean);
      
      if (tokens1.length === 0 || tokens2.length === 0) return null;
      
      const stemmed1 = tokens1.map(stemWord).filter(Boolean);
      const stemmed2 = tokens2.map(stemWord).filter(Boolean);
      
      const set1 = new Set(stemmed1);
      const set2 = new Set(stemmed2);
      
      const uniqueTo1 = stemmed1.filter(w => !set2.has(w));
      const uniqueTo2 = stemmed2.filter(w => !set1.has(w));
      
      const stopWords = new Set([
        'request', 'booking', 'service', 'order', 'delivery', 'type', 'status', 
        'job', 'task', 'complaint', 'assistance', 'call', 'on', 'for', 'to', 
        'a', 'the', 'and', 'of', 'in', 'with', 'by', 'at', 'need', 'needed',
        'please', 'want', 'do', 'make', 'get', 'issue'
      ]);
      
      const sigUniqueTo1 = uniqueTo1.filter(w => !stopWords.has(w));
      const sigUniqueTo2 = uniqueTo2.filter(w => !stopWords.has(w));
      
      const sigDiffCount1 = sigUniqueTo1.length;
      const sigDiffCount2 = sigUniqueTo2.length;
      
      const sigStemmed1 = stemmed1.filter(w => !stopWords.has(w));
      const sigStemmed2 = stemmed2.filter(w => !stopWords.has(w));

      // Safeguard: If either service has <= 1 significant words, they must have the exact same set of significant words to be similar
      const minSigLength = Math.min(sigStemmed1.length, sigStemmed2.length);
      if (minSigLength <= 1) {
        if (sigUniqueTo1.length === 0 && sigUniqueTo2.length === 0) {
          return {
            isSimilar: true,
            reason: "Same core service names (differing only by stop words/word order)"
          };
        }
        return null; // Otherwise, do not match on a single word!
      }

      // Case 1: Exact match of core words (differing only by stop words/word order)
      if (sigDiffCount1 === 0 && sigDiffCount2 === 0) {
        return {
          isSimilar: true,
          reason: "Same core service names (differing only by stop words/word order)"
        };
      }
      
      // Case 2: One is a subset of the other, and the only extra words in the larger one are 1-2 words
      const isSubset1 = uniqueTo1.length === 0;
      const isSubset2 = uniqueTo2.length === 0;
      
      if (isSubset1 && uniqueTo2.length <= 2) {
        return {
          isSimilar: true,
          reason: `New service adds 1-2 words: "${uniqueTo2.join(', ')}"`
        };
      }
      
      if (isSubset2 && uniqueTo1.length <= 2) {
        return {
          isSimilar: true,
          reason: `Existing service has 1-2 extra words: "${uniqueTo1.join(', ')}"`
        };
      }
      
      // Case 3: Overlap of at least 2 significant words, with at most 1 differing significant word each
      if (sigStemmed1.length > 0 && sigStemmed2.length > 0) {
        const sigSet1 = new Set(sigStemmed1);
        const sigSet2 = new Set(sigStemmed2);
        const intersection = sigStemmed1.filter(w => sigSet2.has(w));
        
        if (intersection.length >= 2 && sigDiffCount1 <= 1 && sigDiffCount2 <= 1) {
          return {
            isSimilar: true,
            reason: "Core words overlap (differing by at most 1 significant word)"
          };
        }
      }
      
      return null;
    }

    // Combined similarity engine
    function calculateSimilarity(str1, str2) {
      if (!str1 || !str2) return 0;
      if (isCategoryMismatch(str1, str2)) return 0;
      
      const s1 = str1.trim().toLowerCase();
      const s2 = str2.trim().toLowerCase();
      
      if (s1 === s2) return 1.0;
      
      const jw = getJaroWinkler(s1, s2);
      if (jw < 0.5) return jw;
      
      const lev = getLevenshteinSimilarity(s1, s2);
      return (jw * 0.75) + (lev * 0.25);
    }

    // Intelligent difference analyzer for audit reports
    function analyzeServiceDifference(original, standard) {
      if (!standard) return "New service not present in standard names";
      if (original === standard) return "None (Exact Match)";
      
      const originalLower = original.toLowerCase();
      const standardLower = standard.toLowerCase();
      
      const anomalies = [];
      
      // 1. Case Mismatch
      if (originalLower === standardLower) {
        return "Case / Capitalization mismatch only";
      }
      
      // 2. Space Anomalies
      const hasDoubleSpaceOrig = original.includes("  ");
      const hasDoubleSpaceStd = standard.includes("  ");
      const hasNbsOrig = original.includes(" ") || original.includes("&nbsp;");
      const hasNbsStd = standard.includes(" ") || standard.includes("&nbsp;");
      
      if (hasNbsStd && !hasNbsOrig) {
        anomalies.push("Missing required non-breaking space (\\u00a0)");
      }
      if (hasDoubleSpaceStd && !hasDoubleSpaceOrig) {
        anomalies.push("Missing required double spacing");
      }
      if (hasDoubleSpaceOrig && !hasDoubleSpaceStd) {
        anomalies.push("Extra double spacing present");
      }
      
      // 3. Typo / Spelling checks
      const checkTypo = (w1, w2, label) => {
        if (originalLower.includes(w1) && standardLower.includes(w2)) {
          anomalies.push(`Spelling typo in '${label}'`);
        }
      };
      
      checkTypo("assisstance", "assistance", "Assistance");
      checkTypo("assistance", "assisstance", "Assisstance (Standard Spelling error)");
      checkTypo("show shiner", "shoe shiner", "Shoe Shiner vs Show Shiner");
      checkTypo("cooling", "coolling", "Cooling vs Coolling (Standard Spelling error)");
      
      // 4. Phrasing / Suffix differences
      const endInNeeded = originalLower.endsWith("needed") || originalLower.endsWith("need");
      const endInReq = standardLower.endsWith("required") || standardLower.endsWith("require");
      if (endInNeeded && endInReq) {
        anomalies.push("Phrasing suffix variant ('needed' vs 'required')");
      }
      
      const endInIssue = originalLower.endsWith("issue") || originalLower.endsWith("issues");
      const endInProblem = standardLower.endsWith("problem") || standardLower.endsWith("problems") || standardLower.endsWith("leakage") || standardLower.endsWith("leakages");
      if (endInIssue && endInProblem) {
        anomalies.push("Phrasing suffix variant ('issue' vs standard class)");
      }

      // 5. Fallback character differences
      if (anomalies.length === 0) {
        const diffLen = Math.abs(original.length - standard.length);
        if (diffLen > 0) {
          anomalies.push(`Minor spelling/phrasing mismatch (${diffLen} chars diff)`);
        } else {
          anomalies.push("Character/spelling substitution");
        }
      }
      
      return anomalies.join(", ");
    }


    // --- Main React Component ---
    const App = () => {
      const [jsonRawText, setJsonRawText] = useState("");
      const [jsonParsedData, setJsonParsedData] = useState(null);
      const [jsonCount, setJsonCount] = useState(0);
      const [jsonFileName, setJsonFileName] = useState("");
      const [jsonError, setJsonError] = useState("");
      
      const [fuzzyThreshold, setFuzzyThreshold] = useState(0.80);
      const [isMatching, setIsMatching] = useState(false);
      const [matchResults, setMatchResults] = useState(null);
      
      const [alertMsg, setAlertMsg] = useState({ type: '', text: '' });
      const [dragOverJson, setDragOverJson] = useState(false);

      // Search filters for Box 3 and Box 4
      const [existingSearchTerm, setExistingSearchTerm] = useState("");
      const [newSearchTerm, setNewSearchTerm] = useState("");
      const [similarSearchTerm, setSimilarSearchTerm] = useState("");
      const [ledgerSearchTerm, setLedgerSearchTerm] = useState("");
      
      // Checkbox selections for Box 3 (existing) and Box 4 (new/to add)
      const [selectedExisting, setSelectedExisting] = useState(new Set());
      const [selectedNew, setSelectedNew] = useState(new Set());
      const [manuallyApprovedNew, setManuallyApprovedNew] = useState(new Set());
      const [maximizedBox, setMaximizedBox] = useState(null);
      const [activeTab, setActiveTab] = useState("dashboard");
      const [summarySearchTerm, setSummarySearchTerm] = useState("");
      const [summaryFilterStatus, setSummaryFilterStatus] = useState("all");

      // --- SLA Table Module State Hooks ---
      const [activeModule, setActiveModule] = useState("matcher"); // "matcher" or "slaTable"
      const [selectedProperty, setSelectedProperty] = useState("DV");
      const [dbSiteId, setDbSiteId] = useState("YOUR_SITE_ID");
      const [slaQueryProperty, setSlaQueryProperty] = useState("DV");
      const [dbSlaFieldName, setDbSlaFieldName] = useState("sla");
      
      const createEmptySlaRow = (service = "", type = "COMPLAINT", sla = "", department = "ENGINEERING") => ({
        id: Date.now() + Math.random().toString(36).substr(2, 9),
        service,
        type,
        sla,
        department,
        isCorrected: false,
        isSlaFilled: false,
        originalService: ""
      });

      // Default worksheet has 5 empty rows
      const [userTableRows, setUserTableRows] = useState([
        createEmptySlaRow(),
        createEmptySlaRow(),
        createEmptySlaRow(),
        createEmptySlaRow(),
        createEmptySlaRow()
      ]);
      const [masterTableRows, setMasterTableRows] = useState(STANDARD_SERVICES_SLA_DATA);
      const [userPasteText, setUserPasteText] = useState("");
      const [masterSearchTerm, setMasterSearchTerm] = useState("");
      const [slaSyncSummary, setSlaSyncSummary] = useState(null);
      const [isPasteCollapsed, setIsPasteCollapsed] = useState(true);

      // Auto-load property CSV services when selectedProperty changes
      useEffect(() => {
        if (selectedProperty && typeof PROPERTY_CSV_DATA !== 'undefined' && PROPERTY_CSV_DATA && PROPERTY_CSV_DATA[selectedProperty]) {
          const rawData = PROPERTY_CSV_DATA[selectedProperty];
          const filtered = rawData.filter(item => {
            if (!item) return false;
            const sVal = item.sla ? item.sla.toString().trim().toLowerCase() : "";
            return !["n/a", "na", "n.a"].includes(sVal);
          });
          setJsonParsedData(filtered);
          setJsonCount(filtered.length);
          setJsonFileName(`${selectedProperty} Preloaded Services`);
        }
      }, [selectedProperty]);

      // Auto-run standardisation matching when jsonParsedData changes
      useEffect(() => {
        if (jsonParsedData && jsonParsedData.length > 0) {
          runMatchingProcess();
        } else {
          setMatchResults(null);
        }
      }, [jsonParsedData, fuzzyThreshold]);

      const fileInputJsonRef = useRef(null);

      // Active standard services filtered by selectedProperty SLA exclusions
      const activeStandardServices = useMemo(() => {
        return masterTableRows.filter(s => {
          if (!selectedProperty) return true;
          const propSla = (s.properties && s.properties[selectedProperty]) ? s.properties[selectedProperty].toString().trim() : "";
          const baseSla = s.sla ? s.sla.toString().trim() : "";
          const resolved = parseAndConvertSla(propSla, baseSla);
          return resolved !== "N/A";
        });
      }, [masterTableRows, selectedProperty]);

      // Array of active standard service names for matching
      const activeStandardServiceNames = useMemo(() => {
        return activeStandardServices.map(s => s.service);
      }, [activeStandardServices]);

      // --- SLA Table Sync Helpers ---
      const getServiceMetadata = (name) => {
        if (!name) return { type: "COMPLAINT", sla: "15", baseSla: "15", department: "ENGINEERING", originalSla: "", originalPropSla: "" };
        const found = masterTableRows.find(s => s.service.toLowerCase() === name.toLowerCase());
        if (!found) return { type: "COMPLAINT", sla: "15", baseSla: "15", department: "ENGINEERING", originalSla: "", originalPropSla: "" };
        
        const baseSla = found.sla ? found.sla.toString().trim() : "";
        const propSla = (selectedProperty && found.properties && found.properties[selectedProperty]) ? found.properties[selectedProperty].toString().trim() : "";
        
        const parsedProp = parseAndConvertSla(propSla, baseSla);
        const parsedBase = parseAndConvertSla(baseSla, propSla);
        
        return {
          type: found.type,
          sla: parsedProp.toString(),
          baseSla: parsedBase.toString(),
          department: found.department,
          originalSla: found.sla,
          originalPropSla: found.properties ? found.properties[selectedProperty] : ""
        };
      };

      const syncExistingToSlaTable = () => {
        if (selectedExisting.size === 0) {
          showAlert('warning', 'Please select at least one existing service to synchronize.');
          return;
        }
        
        const newSlaRows = Array.from(selectedExisting).map(name => {
          const meta = getServiceMetadata(name);
          return createEmptySlaRow(name, meta.type, meta.sla.toString(), meta.department);
        });
        
        setUserTableRows(prev => {
          const filteredPrev = prev.filter(r => r.service.trim() !== "");
          return [...filteredPrev, ...newSlaRows];
        });
        
        setActiveModule("slaTable");
        showAlert('success', `Successfully synchronized ${newSlaRows.length} existing services directly into the SLA Worksheet!`);
      };

      const syncNewToSlaTable = () => {
        if (selectedNew.size === 0) {
          showAlert('warning', 'Please select at least one missing service to synchronize.');
          return;
        }
        
        const newSlaRows = Array.from(selectedNew).map(name => {
          const meta = getServiceMetadata(name);
          return createEmptySlaRow(name, meta.type, meta.sla.toString(), meta.department);
        });
        
        setUserTableRows(prev => {
          const filteredPrev = prev.filter(r => r.service.trim() !== "");
          return [...filteredPrev, ...newSlaRows];
        });
        
        setActiveModule("slaTable");
        showAlert('success', `Successfully synchronized ${newSlaRows.length} missing services directly into the SLA Worksheet!`);
      };

      const showAlert = (type, text) => {
        setAlertMsg({ type, text });
        setTimeout(() => setAlertMsg({ type: '', text: '' }), 6000);
      };

      // Inline SVG Icons rendered natively. No Lucide side effects.

      // Parse JSON helper safely
      const parseJsonContent = (text) => {
        setJsonError("");
        if (!text.trim()) {
          setJsonParsedData(null);
          setJsonCount(0);
          return;
        }

        try {
          let parsed = null;
          const cleanText = text.trim();
          
          // 1. Try JSON Array format
          if (cleanText.startsWith('[') && cleanText.endsWith(']')) {
            try {
              parsed = JSON.parse(cleanText);
            } catch (e) {
              // Try replacing single quotes with double quotes
              try {
                const doubleQuotesText = cleanText.replace(/'/g, '"');
                parsed = JSON.parse(doubleQuotesText);
              } catch (e2) {
                // Manual extraction of items inside brackets
                const contentOnly = cleanText.slice(1, -1);
                // split by comma not inside quotes
                const items = contentOnly.split(/,(?=(?:(?:[^"]*"){2})*[^"]*$)/);
                parsed = items.map(item => {
                  return item.trim().replace(/^['"]|['"]$/g, '').trim();
                }).filter(Boolean);
              }
            }
          } 
          // 2. Try JSON Object / consecutive MongoDB NDJSON format
          else if (cleanText.includes('{') && cleanText.includes('}')) {
            const lines = cleanText.split(/\\n+/);
            const items = [];
            let successfullyParsedLines = 0;
            
            for (let i = 0; i < lines.length; i++) {
              const line = lines[i].trim();
              if (line) {
                try {
                  items.push(JSON.parse(line));
                  successfullyParsedLines++;
                } catch (e) {
                  // Fallback
                }
              }
            }

            if (successfullyParsedLines > 0) {
              parsed = items;
            } else {
              try {
                const wrapped = '[' + cleanText.replace(/}\\s*{/g, '},{') + ']';
                parsed = JSON.parse(wrapped);
              } catch (e3) {
                // If it fails, default to newline-separated strings
                parsed = cleanText.split(/\\n+/).map(s => s.trim()).filter(Boolean);
              }
            }
          }
          // 3. Simple list of service names (newline-separated or comma-separated raw strings)
          else {
            if (cleanText.includes('\\n')) {
              parsed = cleanText.split(/\\n+/).map(s => s.trim()).filter(Boolean);
            } else if (cleanText.includes(',')) {
              parsed = cleanText.split(',').map(s => s.trim()).filter(Boolean);
            } else {
              parsed = [cleanText];
            }
          }

          if (!Array.isArray(parsed)) {
            parsed = [parsed];
          }

          // Filter out explicit "N/A" SLA services
          const filtered = parsed.filter(item => {
            if (!item) return false;
            let slaVal = "";
            if (typeof item === 'string') {
              slaVal = ""; // service name alone has no SLA
            } else if (item && typeof item === 'object') {
              slaVal = String(item.sla || item.slaMinutes || item.tat || item.tatMinutes || "").trim().toLowerCase();
            }
            return !["n/a", "na", "n.a"].includes(slaVal);
          });

          setJsonParsedData(filtered);
          setJsonCount(filtered.length);
          setManuallyApprovedNew(new Set()); // Reset manual overrides on new input
          showAlert('success', `Parsed input successfully! Found ${parsed.length} service entries.`);
        } catch (err) {
          setJsonError(err.message);
          setJsonParsedData(null);
          setJsonCount(0);
        }
      };

      const handleJsonUpload = (e) => {
        const file = e.target.files[0];
        if (!file) return;
        setJsonFileName(file.name);

        const reader = new FileReader();
        reader.onload = (evt) => {
          setJsonRawText(evt.target.result);
          parseJsonContent(evt.target.result);
        };
        reader.readAsText(file);
      };

      const handleJsonTextareaChange = (e) => {
        const text = e.target.value;
        setJsonRawText(text);
        parseJsonContent(text);
      };

      // Reset App
      const handleReset = () => {
        setJsonRawText("");
        setJsonParsedData(null);
        setJsonCount(0);
        setJsonFileName("");
        setJsonError("");
        setMatchResults(null);
        setExistingSearchTerm("");
        setNewSearchTerm("");
        setSimilarSearchTerm("");
        setSelectedExisting(new Set());
        setSelectedNew(new Set());
        setManuallyApprovedNew(new Set());
        setMaximizedBox(null);
        setActiveTab("dashboard");
        setSummarySearchTerm("");
        setSummaryFilterStatus("all");
        
        // Reset SLA states
        setUserTableRows([
          createEmptySlaRow(),
          createEmptySlaRow(),
          createEmptySlaRow(),
          createEmptySlaRow(),
          createEmptySlaRow()
        ]);
        setMasterTableRows(STANDARD_SERVICES_SLA_DATA);
        setUserPasteText("");
        setMasterSearchTerm("");
        setSlaSyncSummary(null);
        setIsPasteCollapsed(true);
        
        showAlert('info', 'Application state reset.');
      };

      // --- SLA Table Sync & Export logic ---
      const handleUserCellEdit = (rowId, field, value) => {
        setUserTableRows(prev => prev.map(row => {
          if (row.id === rowId) {
            const updatedRow = { ...row, [field]: value };
            if (field === 'sla') {
              updatedRow.isSlaFilled = false;
            }
            if (field === 'service') {
              updatedRow.isCorrected = false;
            }
            return updatedRow;
          }
          return row;
        }));
      };

      const handleLoadPastedData = (isAppend = false) => {
        if (!userPasteText.trim()) {
          showAlert('warning', 'Please paste some text first in the clipboard paste uploader.');
          return;
        }
        
        const lines = userPasteText.split(/\\r?\\n/);
        const parsedRows = [];
        
        lines.forEach(line => {
          const cleanLine = line.trim();
          if (!cleanLine) return;
          
          let fields = [];
          if (cleanLine.includes('\\t')) {
            fields = cleanLine.split('\\t');
          } else if (cleanLine.includes('|')) {
            fields = cleanLine.split('|');
          } else {
            fields = cleanLine.split(',');
          }
          
          const trimFields = fields.map(f => f.trim().replace(/^['"]|['"]$/g, '').trim());
          
          const serviceName = trimFields[0] || "";
          if (!serviceName) return;
          
          const type = trimFields[1] || "COMPLAINT";
          const sla = trimFields[2] || "";
          const department = trimFields[3] || "ENGINEERING";
          
          parsedRows.push(createEmptySlaRow(serviceName, type, sla, department));
        });
        
        if (parsedRows.length === 0) {
          showAlert('error', 'Could not parse any service rows from the pasted text. Check your format.');
          return;
        }
        
        if (isAppend) {
          setUserTableRows(prev => [...prev.filter(row => row.service.trim() !== ""), ...parsedRows]);
          showAlert('success', `Successfully appended ${parsedRows.length} services from paste uploader.`);
        } else {
          setUserTableRows(parsedRows);
          showAlert('success', `Successfully loaded ${parsedRows.length} services into the active worksheet.`);
        }
        
        setUserPasteText("");
        setIsPasteCollapsed(true);
      };

      const handleCompareAndSync = () => {
        let filledCount = 0;
        let correctedNamesCount = 0;
        
        const updatedRows = userTableRows.map(row => {
          const originalSrv = row.service.trim();
          if (!originalSrv) return row;
          
          let bestMatch = null;
          let highestScore = 0;
          
          for (const stdRow of activeStandardServices) {
            const score = calculateSimilarity(originalSrv, stdRow.service);
            if (score > highestScore) {
              highestScore = score;
              bestMatch = stdRow;
            }
          }
          
          const isGoodMatch = highestScore >= fuzzyThreshold;
          
          if (isGoodMatch && bestMatch) {
            let isCorrected = false;
            let isSlaFilled = false;
            let newName = row.service;
            let newSla = row.sla;
            let newType = row.type;
            let newDept = row.department;
            
            // 1. Correct Service Name (casing / spelling standardisation)
            if (originalSrv !== bestMatch.service) {
              newName = bestMatch.service;
              isCorrected = true;
              correctedNamesCount++;
            }
            
            // Get dynamically resolved metadata with fallbacks
            const meta = getServiceMetadata(bestMatch.service);
            
            // 2. Sync SLA time of the property (always show property SLA, fallback to SLA TAT if missing)
            const standardSla = meta.sla.toString();
            if (row.sla !== standardSla || !row.isSlaFilled) {
              newSla = standardSla;
              isSlaFilled = true;
              filledCount++;
            }
            
            // 3. Fill missing type and department
            if (!row.type) {
              newType = bestMatch.type;
            }
            if (!row.department || row.department === "ENGINEERING") {
              newDept = bestMatch.department;
            }
            
            return {
              ...row,
              service: newName,
              sla: newSla,
              type: newType,
              department: newDept,
              isCorrected: isCorrected || row.isCorrected,
              isSlaFilled: isSlaFilled || row.isSlaFilled,
              originalService: row.originalService || originalSrv,
              matchScore: highestScore
            };
          } else {
            return {
              ...row,
              matchScore: highestScore
            };
          }
        });
        
        setUserTableRows(updatedRows);
        
        setSlaSyncSummary({
          filledCount,
          correctedNamesCount,
          totalCompared: updatedRows.filter(r => r.service.trim()).length
        });
        
        showAlert('success', `SLAs Synchronized! Automatically filled ${filledCount} missing SLA times and corrected ${correctedNamesCount} service names.`);
      };

      const handleExportToExcel = () => {
        const activeRows = userTableRows.filter(row => row.service.trim() !== "");
        
        if (activeRows.length === 0) {
          showAlert('warning', 'The worksheet is empty. Please enter or paste some service data first.');
          return;
        }
        
        const data = activeRows.map((row) => ({
          "Service / Ticket Type": row.service,
          "Type": row.type,
          "Owner": row.department,
          "SLA": parseInt(row.sla, 10) || 0
        }));
        
        const worksheet = XLSX.utils.json_to_sheet(data);
        const workbook = XLSX.utils.book_new();
        XLSX.utils.book_append_sheet(workbook, worksheet, "Service Type");
        
        const maxProps = [
          { wch: 35 }, // Service / Ticket Type
          { wch: 15 }, // Type
          { wch: 20 }, // Owner
          { wch: 10 }  // SLA
        ];
        worksheet['!cols'] = maxProps;
        
        const fileName = `CM_${selectedProperty}.xlsx`;
        XLSX.writeFile(workbook, fileName);
        showAlert('success', `Successfully exported corrected SLA table as Excel file: ${fileName}`);
      };

      // Matching and conversion trigger
      const runMatchingProcess = () => {
        if (!jsonParsedData || jsonParsedData.length === 0) {
          showAlert('warning', 'Please upload or paste a JSON services configuration first.');
          return;
        }

        setIsMatching(true);
        
        setTimeout(() => {
          try {
            // Pre-process lowercase standard list for exact mapping
            const standardServiceMap = {};
            activeStandardServiceNames.forEach(s => {
              standardServiceMap[s.toLowerCase()] = s;
            });

            const results = jsonParsedData.map((item, index) => {
              let originalName = "";
              if (typeof item === 'string') {
                originalName = item.trim();
              } else if (item && typeof item === 'object') {
                originalName = String(item.service || "").trim();
              }
              
              if (!originalName) {
                return {
                  index,
                  originalName: "[EMPTY NAME]",
                  standardizedName: "[EMPTY NAME]",
                  originalItem: item,
                  matchScore: 0,
                  matchType: "NOMATCH",
                  isDuplicate: false
                };
              }

              const lowerOriginal = originalName.toLowerCase();

              // 1. Exact Match Check
              if (standardServiceMap[lowerOriginal]) {
                return {
                  index,
                  originalName,
                  standardizedName: standardServiceMap[lowerOriginal],
                  bestMatchName: standardServiceMap[lowerOriginal],
                  originalItem: item,
                  matchScore: 1.0,
                  matchType: "EXACT",
                  isDuplicate: false
                };
              }

              // 2. Fuzzy Matching Check against hardcoded array
              let bestMatchName = "";
              let maxScore = 0;

              for (const stdName of activeStandardServiceNames) {
                const score = calculateSimilarity(originalName, stdName);
                if (score > maxScore) {
                  maxScore = score;
                  bestMatchName = stdName;
                }
              }

              const isFuzzyMatch = maxScore >= fuzzyThreshold;

              return {
                index,
                originalName,
                standardizedName: isFuzzyMatch ? bestMatchName : originalName,
                bestMatchName: bestMatchName,
                originalItem: item,
                matchScore: parseFloat(maxScore.toFixed(4)),
                matchType: isFuzzyMatch ? "FUZZY" : "NOMATCH",
                isDuplicate: false
              };
            });

            // 3. Mark duplicate standard target mappings
            const mappedStandardCounts = {};
            results.forEach(res => {
              if (res.matchType !== "NOMATCH") {
                const stdLower = res.standardizedName.toLowerCase();
                mappedStandardCounts[stdLower] = (mappedStandardCounts[stdLower] || 0) + 1;
              }
            });

            results.forEach(res => {
              if (res.matchType !== "NOMATCH") {
                const stdLower = res.standardizedName.toLowerCase();
                if (mappedStandardCounts[stdLower] > 1) {
                  res.isDuplicate = true;
                }
              }
            });

            setMatchResults(results);
            
            // Auto-detect and set the common Site ID filter from parsed items
            let extractedSiteId = "YOUR_SITE_ID";
            for (const res of results) {
              if (res.originalItem && res.originalItem.siteId) {
                extractedSiteId = res.originalItem.siteId.toString();
                break;
              }
            }
            setDbSiteId(extractedSiteId);
            
            // Auto-check all standard-matched existing services by default
            const matchedNames = new Set();
            results.forEach(res => {
              if (res.matchType !== "NOMATCH") {
                matchedNames.add(res.standardizedName);
              }
            });
            setSelectedExisting(matchedNames);
            setSelectedNew(new Set()); // Start with none of the missing ones checked

            setIsMatching(false);
            showAlert('success', `Standardization completed! Matches evaluated against 496 standard services.`);
          } catch (e) {
            setIsMatching(false);
            showAlert('error', `Matching Process Error: ${e.message}`);
          }
        }, 200);
      };

      // --- Drag and Drop JSON ---
      const handleJsonDragOver = (e) => {
        e.preventDefault();
        setDragOverJson(true);
      };
      
      const handleJsonDragLeave = () => {
        setDragOverJson(false);
      };

      const handleJsonDrop = (e) => {
        e.preventDefault();
        setDragOverJson(false);
        const file = e.dataTransfer.files[0];
        if (file) {
          setJsonFileName(file.name);
          const reader = new FileReader();
          reader.onload = (evt) => {
            setJsonRawText(evt.target.result);
            parseJsonContent(evt.target.result);
          };
          reader.readAsText(file);
        }
      };

      // --- Exports ---
      const downloadConvertedJson = () => {
        if (!matchResults) return;

        const convertedData = matchResults.map(res => {
          if (typeof res.originalItem === 'string') {
            return res.standardizedName;
          } else if (res.originalItem && typeof res.originalItem === 'object') {
            const newItem = { ...res.originalItem };
            newItem.service = res.standardizedName;
            return newItem;
          } else {
            return { service: res.standardizedName };
          }
        });

        const isOriginalNdjson = !jsonRawText.trim().startsWith('[');
        const outText = isOriginalNdjson 
          ? convertedData.map(item => JSON.stringify(item)).join('\\n')
          : JSON.stringify(convertedData, null, 2);

        const blob = new Blob([outText], { "type": "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;

        let siteId = "kanha";
        try {
          const firstObj = convertedData[0];
          if (firstObj && firstObj.siteId) {
            siteId = firstObj.siteId;
          }
        } catch(e) {}

        a.download = `${siteId}_standardized_services.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        showAlert('success', 'Standardized JSON downloaded!');
      };

      const copyConvertedJsonToClipboard = () => {
        if (!matchResults) return;

        const convertedData = matchResults.map(res => {
          if (typeof res.originalItem === 'string') {
            return res.standardizedName;
          } else if (res.originalItem && typeof res.originalItem === 'object') {
            const newItem = { ...res.originalItem };
            newItem.service = res.standardizedName;
            return newItem;
          } else {
            return { service: res.standardizedName };
          }
        });

        const isOriginalNdjson = !jsonRawText.trim().startsWith('[');
        const outText = isOriginalNdjson 
          ? convertedData.map(item => JSON.stringify(item)).join('\\n')
          : JSON.stringify(convertedData, null, 2);

        navigator.clipboard.writeText(outText);
        showAlert('success', 'Standardized JSON copied to clipboard!');
      };

      const handleLoadDemoFiles = () => {
        const demoJson = `{
    "_id": "6847fbef539aa1baf5072f8a",
    "service": "AC coolling issues",
    "type": "COMPLAINT",
    "priority": 5,
    "sla": 20,
    "department": "ENGINEERING",
    "companyId": "66fa6fd6b0db6056b32c0447",
    "siteId": "6847b8d2b0db601cb66275cf"
}
{
    "_id": "6847fbef539aa1baf5072f8b",
    "service": "Ac Operating Assistance",
    "type": "REQUEST",
    "priority": 5,
    "sla": 10,
    "department": "ENGINEERING",
    "companyId": "66fa6fd6b0db6056b32c0447",
    "siteId": "6847b8d2b0db601cb66275cf"
}
{
    "_id": "6847fbef539aa1baf5072f8c",
    "service": "TV Assistance Required",
    "type": "REQUEST",
    "priority": 5,
    "sla": 20,
    "department": "ENGINEERING",
    "companyId": "66fa6fd6b0db6056b32c0447",
    "siteId": "6847b8d2b0db601cb66275cf"
}
{
    "_id": "6847fbef539aa1baf5072f8d",
    "service": "Door, Lock And Handle Issue",
    "type": "COMPLAINT",
    "priority": 5,
    "sla": 20,
    "department": "ENGINEERING",
    "companyId": "66fa6fd6b0db6056b32c0447",
    "siteId": "6847b8d2b0db601cb66275cf"
}
{
    "_id": "6847fbef539aa1baf5072f8e",
    "service": "Shower Maintenance Needed",
    "type": "REQUEST",
    "priority": 5,
    "sla": 15,
    "department": "ENGINEERING",
    "companyId": "66fa6fd6b0db6056b32c0447",
    "siteId": "6847b8d2b0db601cb66275cf"
}
{
    "_id": "6847fbef539aa1baf5072f8f",
    "service": "Kitchen Tap is Loose",
    "type": "COMPLAINT",
    "priority": 5,
    "sla": 10,
    "department": "ENGINEERING",
    "companyId": "66fa6fd6b0db6056b32c0447",
    "siteId": "6847b8d2b0db601cb66275cf"
}
{
    "_id": "6847fbef539aa1baf5072f90",
    "service": "New Unheard Hotel Service",
    "type": "COMPLAINT",
    "priority": 5,
    "sla": 30,
    "department": "HOUSEKEEPING",
    "companyId": "66fa6fd6b0db6056b32c0447",
    "siteId": "6847b8d2b0db601cb66275cf"
}`;
        setJsonRawText(demoJson);
        parseJsonContent(demoJson);
        setJsonFileName("samplekanhaservices.json (Demo Cache)");
      };

      const handleLoadDemoArray = () => {
        const demoArray = `[
  "AC coolling issues",
  "Ac Operating Assistance",
  "TV Assistance Required",
  "Door, Lock And Handle Issue",
  "Shower Maintenance Needed",
  "Kitchen Tap is Loose",
  "New Unheard Hotel Service"
]`;
        setJsonRawText(demoArray);
        parseJsonContent(demoArray);
        setJsonFileName("sample_services_array.json (Demo Cache)");
      };

      // --- Split results for Box 3 and Box 4 ---
      
      // Box 3: Existing Services (Exact & Fuzzy matches >= threshold)
      const existingServicesList = useMemo(() => {
        if (!matchResults) return [];
        return matchResults.filter(res => res.matchType !== "NOMATCH");
      }, [matchResults]);

      // Box 4: Services to be Added (Standard services from 496 list NOT present in pasted JSON)
      const missingStandardServices = useMemo(() => {
        if (!matchResults) return [];
        const matchedStandardSet = new Set();
        matchResults.forEach(res => {
          if (res.matchType !== "NOMATCH") {
            matchedStandardSet.add(res.standardizedName.toLowerCase());
          }
        });
        return activeStandardServiceNames.filter(stdService => {
          return !matchedStandardSet.has(stdService.toLowerCase());
        });
      }, [matchResults, activeStandardServiceNames]);

      // Extract unique list of all existing service names in user database (original and standardized)
      const existingServiceNames = useMemo(() => {
        if (!matchResults) return [];
        const names = new Set();
        matchResults.forEach(res => {
          if (res.originalName && res.originalName !== "[EMPTY NAME]") {
            names.add(res.originalName);
          }
          if (res.matchType !== "NOMATCH" && res.standardizedName) {
            names.add(res.standardizedName);
          }
        });
        return Array.from(names);
      }, [matchResults]);

      // Find missing standard services that are similar to already existing services
      const similarDuplicateServices = useMemo(() => {
        if (!matchResults || existingServiceNames.length === 0) return [];
        
        const duplicates = [];
        missingStandardServices.forEach(stdService => {
          // Exclude if manually approved as distinct
          if (manuallyApprovedNew.has(stdService.toLowerCase())) return;
          
          const similarMatches = [];
          for (const existingName of existingServiceNames) {
            const simResult = checkServiceSimilarity(existingName, stdService);
            if (simResult && simResult.isSimilar) {
              similarMatches.push({
                existingName,
                reason: simResult.reason
              });
            }
          }
          
          if (similarMatches.length > 0) {
            duplicates.push({
              standardName: stdService,
              similarTo: similarMatches
            });
          }
        });
        
        return duplicates;
      }, [matchResults, missingStandardServices, existingServiceNames, manuallyApprovedNew]);

      // Filter standard services to exclude similar duplicates, unless manually approved
      const filteredMissingStandardServices = useMemo(() => {
        const similarSet = new Set(similarDuplicateServices.map(d => d.standardName.toLowerCase()));
        return missingStandardServices.filter(stdService => {
          return !similarSet.has(stdService.toLowerCase()) || manuallyApprovedNew.has(stdService.toLowerCase());
        });
      }, [missingStandardServices, similarDuplicateServices, manuallyApprovedNew]);

      // Box 7: Property-wise Master SLA Ledger (exactly 496 services)
      const propertyMasterLedger = useMemo(() => {
        const matchedSet = new Set();
        if (matchResults) {
          matchResults.forEach(res => {
            if (res.matchType !== "NOMATCH" && res.standardizedName) {
              matchedSet.add(res.standardizedName.toLowerCase());
            }
          });
        }
        
        return masterTableRows.map(row => {
          const baseSla = row.sla ? row.sla.toString().trim() : "";
          const propSla = (selectedProperty && row.properties && row.properties[selectedProperty]) ? row.properties[selectedProperty].toString().trim() : "";
          const resolvedSla = parseAndConvertSla(propSla, baseSla);
          
          return {
            service: row.service,
            type: row.type || "COMPLAINT",
            department: row.department || "ENGINEERING",
            sla: resolvedSla,
            isExisting: matchedSet.has(row.service.toLowerCase())
          };
        });
      }, [masterTableRows, matchResults, selectedProperty]);

      const filteredLedgerServices = useMemo(() => {
        const query = ledgerSearchTerm.trim().toLowerCase();
        if (!query) return propertyMasterLedger;
        return propertyMasterLedger.filter(item => 
          item.service.toLowerCase().includes(query) ||
          item.type.toLowerCase().includes(query) ||
          item.department.toLowerCase().includes(query) ||
          item.sla.toString().includes(query) ||
          (item.isExisting ? "matched existing" : "needs creation new").includes(query)
        );
      }, [propertyMasterLedger, ledgerSearchTerm]);

      // Toggles & Selection Handlers
      const toggleExisting = (name) => {
        const next = new Set(selectedExisting);
        if (next.has(name)) {
          next.delete(name);
        } else {
          next.add(name);
        }
        setSelectedExisting(next);
      };

      const toggleNew = (name) => {
        const next = new Set(selectedNew);
        if (next.has(name)) {
          next.delete(name);
        } else {
          next.add(name);
        }
        setSelectedNew(next);
      };

      const selectAllExisting = () => {
        const allNames = existingServicesList.map(res => res.standardizedName);
        setSelectedExisting(new Set(allNames));
      };

      const deselectAllExisting = () => {
        setSelectedExisting(new Set());
      };

      const selectAllNew = () => {
        setSelectedNew(new Set(filteredMissingStandardServices));
      };

      const deselectAllNew = () => {
        setSelectedNew(new Set());
      };

      const selectAllSimilar = () => {
        const next = new Set(selectedNew);
        similarDuplicateServices.forEach(dup => {
          next.add(dup.standardName);
        });
        setSelectedNew(next);
      };

      const deselectAllSimilar = () => {
        const next = new Set(selectedNew);
        similarDuplicateServices.forEach(dup => {
          next.delete(dup.standardName);
        });
        setSelectedNew(next);
      };

      const approveNewService = (stdName) => {
        const next = new Set(manuallyApprovedNew);
        next.add(stdName.toLowerCase());
        setManuallyApprovedNew(next);
        showAlert('success', `"${stdName}" added back to New Services.`);
      };

      const disapproveNewService = (stdName) => {
        const next = new Set(manuallyApprovedNew);
        next.delete(stdName.toLowerCase());
        setManuallyApprovedNew(next);
        // Also remove from selectedNew if they checked it
        const nextSelected = new Set(selectedNew);
        nextSelected.delete(stdName);
        setSelectedNew(nextSelected);
        showAlert('info', `"${stdName}" moved back to Potential Duplicates.`);
      };

      // Box 5: Combined services list (checked existing + checked new/similar)
      const combinedServicesList = useMemo(() => {
        const union = new Set();
        selectedExisting.forEach(name => union.add(name));
        selectedNew.forEach(name => union.add(name));
        return Array.from(union).sort();
      }, [selectedExisting, selectedNew]);


      // --- Filtered lists for Box 3 and Box 4 search inputs ---
      const filteredExistingServices = useMemo(() => {
        return existingServicesList.filter(res => 
          res.originalName.toLowerCase().includes(existingSearchTerm.toLowerCase()) ||
          res.standardizedName.toLowerCase().includes(existingSearchTerm.toLowerCase())
        );
      }, [existingServicesList, existingSearchTerm]);

      const filteredNewServices = useMemo(() => {
        return filteredMissingStandardServices.filter(stdService => 
          stdService.toLowerCase().includes(newSearchTerm.toLowerCase())
        );
      }, [filteredMissingStandardServices, newSearchTerm]);

      const filteredSimilarServices = useMemo(() => {
        return similarDuplicateServices.filter(dup => 
          dup.standardName.toLowerCase().includes(similarSearchTerm.toLowerCase()) ||
          dup.similarTo.some(s => s.existingName.toLowerCase().includes(similarSearchTerm.toLowerCase()))
        );
      }, [similarDuplicateServices, similarSearchTerm]);

      // Comprehensive Audit and Difference analysis list
      const auditReportList = useMemo(() => {
        if (!matchResults) return [];
        
        // 1. Audit reports for pasted active database services
        const pastedAudits = matchResults.map(res => {
          const original = res.originalName;
          const standard = res.matchType !== "NOMATCH" ? res.standardizedName : "";
          const diff = analyzeServiceDifference(original, standard);
          
          let action = "Needs Database Addition";
          let actionClass = "bg-rose-500/15 text-rose-400 border-rose-500/20";
          if (res.matchType === "EXACT") {
            if (original === standard) {
              action = "Perfect Match";
              actionClass = "bg-emerald-500/15 text-emerald-400 border-emerald-500/20";
            } else {
              action = "Casing Corrected";
              actionClass = "bg-teal-500/15 text-teal-400 border-teal-500/20";
            }
          } else if (res.matchType === "FUZZY") {
            action = "Fuzzy Standardized";
            actionClass = "bg-blue-500/15 text-blue-400 border-blue-500/20";
          }
          
          return {
            source: "Pasted Database Input",
            originalName: original,
            standardName: res.matchType !== "NOMATCH" ? standard : "None (Unmatched)",
            matchType: res.matchType,
            matchScore: res.matchScore,
            verdict: diff,
            action: action,
            actionClass: actionClass,
            isDuplicate: res.isDuplicate
          };
        });

        // 2. Audit reports for standard services missing from active database
        const missingAudits = filteredMissingStandardServices.map(stdName => {
          return {
            source: "Missing Standard Service",
            originalName: "None (Missing in pasted input)",
            standardName: stdName,
            matchType: "MISSING",
            matchScore: 0.0,
            verdict: "Standard service missing in your active database configuration",
            action: "Requires Software Creation",
            actionClass: "bg-rose-500/15 text-rose-400 border-rose-500/20",
            isDuplicate: false
          };
        });

        // 3. Audit reports for potential duplicates excluded
        const duplicateAudits = similarDuplicateServices.map(dup => {
          const matchingExistingStr = dup.similarTo.map(s => s.existingName).join(', ');
          return {
            source: "Similar Duplicate Service",
            originalName: `Similar to: ${matchingExistingStr}`,
            standardName: dup.standardName,
            matchType: "DUPLICATE_EXCLUDED",
            matchScore: 0.0,
            verdict: `Excluded to avoid duplicate of: ${matchingExistingStr}`,
            action: "Potential Duplicate Excluded",
            actionClass: "bg-amber-500/15 text-amber-400 border-amber-500/20",
            isDuplicate: true
          };
        });

        return [...pastedAudits, ...missingAudits, ...duplicateAudits];
      }, [matchResults, filteredMissingStandardServices, similarDuplicateServices]);

      // Filtered audit list for the search and status filters on the Summary tab
      const filteredAuditReport = useMemo(() => {
        return auditReportList.filter(item => {
          // Status filter
          if (summaryFilterStatus === "corrected") {
            if (item.action !== "Casing Corrected" && item.action !== "Fuzzy Standardized") return false;
          } else if (summaryFilterStatus === "exact") {
            if (item.action !== "Perfect Match") return false;
          } else if (summaryFilterStatus === "new") {
            if (item.action !== "Needs Database Addition" && item.action !== "Requires Software Creation" && item.action !== "Potential Duplicate Excluded") return false;
          }
          
          // Search term filter
          const term = summarySearchTerm.toLowerCase().trim();
          if (!term) return true;
          return (
            item.originalName.toLowerCase().includes(term) ||
            item.standardName.toLowerCase().includes(term) ||
            item.verdict.toLowerCase().includes(term) ||
            item.action.toLowerCase().includes(term)
          );
        });
      }, [auditReportList, summarySearchTerm, summaryFilterStatus]);

      // Metrics
      const metrics = useMemo(() => {
        if (!matchResults) return { total: 0, existing: 0, new: 0, similar: 0, duplicates: 0 };
        const existing = existingServicesList.length;
        const newCount = filteredMissingStandardServices.length;
        const similarCount = similarDuplicateServices.length;
        
        let duplicates = 0;
        matchResults.forEach(res => {
          if (res.isDuplicate) duplicates++;
        });

        return {
          total: matchResults.length,
          existing,
          new: newCount,
          similar: similarCount,
          duplicates
        };
      }, [matchResults, existingServicesList, filteredMissingStandardServices, similarDuplicateServices]);

      // Generate MongoDB Update Query for renaming incorrect and non-standardized fuzzy & exact casing matches
      const mongoUpdateQuery = useMemo(() => {
        if (!matchResults) return "";
        
        const itemsToRename = matchResults.filter(res => 
          res.matchType !== "NOMATCH" &&
          selectedExisting.has(res.standardizedName) &&
          res.originalName.trim() !== res.standardizedName.trim()
        );
        
        if (itemsToRename.length === 0) {
          return `// All active services are already perfectly standardized!\n// No updates needed.`;
        }

        // Deduplicate renames by unique originalName (case-insensitive) to prevent duplicate branches in $switch
        const uniqueRenames = [];
        const seenOriginals = new Set();
        for (const res of itemsToRename) {
          const lowerOrig = res.originalName.toLowerCase();
          if (!seenOriginals.has(lowerOrig)) {
            seenOriginals.add(lowerOrig);
            uniqueRenames.push(res);
          }
        }

        const siteId = dbSiteId.trim() || "YOUR_SITE_ID";

        const isHex24 = /^[0-9a-fA-F]{24}$/.test(siteId);
        const siteIdFilter = isHex24 
          ? `siteId: { $in: ["${siteId}", ObjectId("${siteId}")] }`
          : `siteId: "${siteId}"`;

        const writeOps = uniqueRenames.map(res => {
          const escOriginal = res.originalName.replace(/"/g, '\\\"');
          const escStd = res.standardizedName.replace(/"/g, '\\\"');
          return `  {\n    updateMany: {\n      filter: { ${siteIdFilter.replace(/\\n/g, '')}, service: "${escOriginal}" },\n      update: { $set: { service: "${escStd}" } }\n    }\n  }`;
        });

        return `db.getCollection("work_order_service_preference").bulkWrite([\n${writeOps.join(",\\n")}\n]);`;
      }, [matchResults, selectedProperty, dbSiteId, selectedExisting]);

      const mongoUpdateCount = useMemo(() => {
        if (!matchResults) return 0;
        const itemsToRename = matchResults.filter(res => 
          res.matchType !== "NOMATCH" &&
          selectedExisting.has(res.standardizedName) &&
          res.originalName.trim() !== res.standardizedName.trim()
        );
        const seenOriginals = new Set();
        let count = 0;
        for (const res of itemsToRename) {
          const lowerOrig = res.originalName.toLowerCase();
          if (!seenOriginals.has(lowerOrig)) {
            seenOriginals.add(lowerOrig);
            count++;
          }
        }
        return count;
      }, [matchResults, selectedExisting]);

      // Generate MongoDB SLA Standardization Query
      const mongoSlaUpdateQuery = useMemo(() => {
        if (!matchResults) return "";

        const itemsToUpdate = matchResults.filter(res => 
          res.matchType !== "NOMATCH" &&
          selectedExisting.has(res.standardizedName)
        );
        
        if (itemsToUpdate.length === 0) {
          return `// No matched services available to update SLAs.`;
        }

        // Deduplicate by standardizedName (case-insensitive) to prevent duplicate updates
        const uniqueSlaUpdates = [];
        const seenBestMatch = new Set();
        for (const res of itemsToUpdate) {
          const lowerBest = res.standardizedName.toLowerCase();
          if (!seenBestMatch.has(lowerBest)) {
            seenBestMatch.add(lowerBest);
            uniqueSlaUpdates.push(res);
          }
        }

        // Helper to resolve the standard SLA for the selected property with base fallback
        const getSlaForService = (serviceName) => {
          const found = masterTableRows.find(s => s.service.toLowerCase() === serviceName.toLowerCase());
          if (!found) return null;
          
          const baseSla = found.sla ? found.sla.toString().trim() : "";
          const propSla = (slaQueryProperty && found.properties && found.properties[slaQueryProperty]) ? found.properties[slaQueryProperty].toString().trim() : "";
          
          return parseAndConvertSla(propSla, baseSla);
        };

        // Determine if current pasted JSON has SLA fields
        const hasSlaField = jsonParsedData && jsonParsedData.some(item => 
          item && typeof item === 'object' && ('sla' in item || 'slaMinutes' in item || 'tat' in item || 'tatMinutes' in item)
        );

        const slaFieldName = dbSlaFieldName.trim() || "sla";
        const siteId = dbSiteId.trim() || "YOUR_SITE_ID";
        const isHex24 = /^[0-9a-fA-F]{24}$/.test(siteId);
        const siteIdFilter = isHex24 
          ? `siteId: { $in: ["${siteId}", ObjectId("${siteId}")] }`
          : `siteId: "${siteId}"`;

        const writeOps = [];

        for (const res of uniqueSlaUpdates) {
          const stdSla = getSlaForService(res.standardizedName);
          if (stdSla === null || stdSla === undefined) {
            continue; 
          }

          const numericSla = stdSla;
          if (isNaN(numericSla)) {
            continue; // Skip non-numerical values
          }

          // Comparison checks
          if (hasSlaField && res.originalItem) {
            const currentSlaStr = String(res.originalItem.sla || res.originalItem.slaMinutes || res.originalItem.tat || res.originalItem.tatMinutes || "").trim();
            const currentSlaNum = parseInt(currentSlaStr, 10);
            if (!isNaN(currentSlaNum) && currentSlaNum === numericSla) {
              continue; // Skip if current SLA is already identical to standard
            }
          }

          const escStdName = res.standardizedName.replace(/"/g, '\\\"');
          writeOps.push(`  {\n    updateMany: {\n      filter: { ${siteIdFilter.replace(/\\n/g, '')}, service: "${escStdName}" },\n      update: { $set: { ${slaFieldName}: ${numericSla} } }\n    }\n  }`);
        }

        if (writeOps.length === 0) {
          return `// All active services already have standardized SLAs!\n// No updates needed.`;
        }

        return `db.getCollection("work_order_service_preference").bulkWrite([\n${writeOps.join(",\\n")}\n]);`;
      }, [matchResults, dbSiteId, slaQueryProperty, dbSlaFieldName, masterTableRows, jsonParsedData, selectedExisting]);

      const mongoSlaUpdateCount = useMemo(() => {
        if (!mongoSlaUpdateQuery || mongoSlaUpdateQuery.startsWith("//")) return 0;
        const matches = mongoSlaUpdateQuery.match(/updateMany/g);
        return matches ? matches.length : 0;
      }, [mongoSlaUpdateQuery]);



      return (
        <div className="flex flex-col min-h-screen">
          
          {/* Header */}
          <header className="glass-panel sticky top-0 z-40 border-b border-white/5 py-4 px-6 md:px-12 flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-tr from-brand-600 to-emerald-400 p-2.5 rounded-xl shadow-[0_0_15px_rgba(20,184,166,0.3)]">
                <Icon name="check-square" className="text-white w-6 h-6" />
              </div>
              <div>
                <h1 className="text-2xl md:text-3xl font-display font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-teal-400 via-emerald-300 to-blue-400">
                  HotelOps Service Standardizer
                </h1>
                <p className="text-xs md:text-sm text-slate-400 font-sans">Convert, verify, and filter database service configurations using 496 hardcoded standard service names</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-3">
              {/* Module Toggle Switch */}
              <div className="flex bg-dark-950 p-1 border border-white/5 rounded-xl mr-2 shadow-inner">
                <button
                  onClick={() => setActiveModule("matcher")}
                  className={`px-3 py-1.5 rounded-lg text-[10px] font-extrabold flex items-center gap-1.5 transition-all ${
                    activeModule === "matcher"
                      ? "bg-gradient-to-tr from-brand-600 to-emerald-500 text-white shadow"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  <Icon name="sliders" className="w-3 h-3" />
                  Matcher Module
                </button>
                <button
                  onClick={() => setActiveModule("slaTable")}
                  className={`px-3 py-1.5 rounded-lg text-[10px] font-extrabold flex items-center gap-1.5 transition-all ${
                    activeModule === "slaTable"
                      ? "bg-gradient-to-tr from-brand-600 to-emerald-500 text-white shadow"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  <Icon name="check-square" className="w-3 h-3" />
                  SLA Table Module
                </button>
              </div>

              {/* Global Property Selector */}
              <div className="flex items-center gap-1 bg-dark-950 p-1 border border-white/5 rounded-xl mr-2 shadow-inner">
                <span className="text-[9px] font-extrabold uppercase text-slate-500 pl-1.5">Property:</span>
                <select
                  value={selectedProperty}
                  onChange={(e) => setSelectedProperty(e.target.value)}
                  className="bg-transparent border-none text-[10px] font-extrabold text-teal-400 py-1.5 px-2 rounded-lg focus:ring-0 focus:outline-none cursor-pointer max-w-[130px] font-sans"
                >
                  {PROPERTY_NAMES.map(prop => (
                    <option key={prop} value={prop} className="bg-dark-950 text-slate-300 font-extrabold">{prop}</option>
                  ))}
                </select>
              </div>

              <button 
                onClick={handleLoadDemoFiles}
                className="px-3.5 py-1.5 rounded-lg border border-slate-700 text-slate-300 bg-dark-800/50 hover:bg-dark-700 text-xs font-semibold flex items-center gap-1.5 transition-all shadow-md"
              >
                <Icon name="database" className="w-3.5 h-3.5" />
                Load Sample JSON
              </button>

              <button 
                onClick={handleLoadDemoArray}
                className="px-3.5 py-1.5 rounded-lg border border-slate-700 text-slate-300 bg-dark-800/50 hover:bg-dark-700 text-xs font-semibold flex items-center gap-1.5 transition-all shadow-md"
              >
                <Icon name="database" className="w-3.5 h-3.5" />
                Load Sample Array
              </button>
              
              <button 
                onClick={handleReset}
                className="px-3 py-1.5 rounded-lg border border-rose-900/30 text-rose-400 bg-rose-950/10 hover:bg-rose-900/20 text-xs font-semibold flex items-center gap-1.5 transition-all shadow-md"
              >
                <Icon name="rotate-ccw" className="w-3.5 h-3.5" />
                Reset App
              </button>
            </div>
          </header>

          {/* Main Body */}
          <main className="flex-grow p-6 md:p-8 max-w-[1850px] mx-auto w-full flex flex-col gap-6 animate-slide-up">
            
            {activeModule === "matcher" ? (
              <>
                {/* Premium Tab Navigation selector */}
                <div className="flex items-center space-x-2 border-b border-white/5 pb-2 bg-transparent">
              <button 
                onClick={() => setActiveTab("dashboard")}
                className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-semibold transition-all ${
                  activeTab === "dashboard" 
                    ? "bg-gradient-to-tr from-brand-600 to-emerald-500 text-white shadow-md shadow-brand-500/10" 
                    : "text-slate-400 hover:text-white hover:bg-white/5"
                }`}
              >
                <Icon name="sliders" className="w-4 h-4" />
                Active Match Dashboard
              </button>
              
              <button 
                onClick={() => setActiveTab("summary")}
                className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-semibold transition-all ${
                  activeTab === "summary" 
                    ? "bg-gradient-to-tr from-brand-600 to-emerald-500 text-white shadow-md shadow-brand-500/10" 
                    : "text-slate-400 hover:text-white hover:bg-white/5"
                }`}
              >
                <Icon name="check-square" className="w-4 h-4" />
                Standardization Summary & Audit
                {matchResults && (
                  <span className="text-[10px] bg-white/10 px-2 py-0.5 rounded-full font-mono ml-1.5">
                    {auditReportList.length}
                  </span>
                )}
              </button>
            </div>

            {/* Alert bar */}
            {alertMsg.text && (
              <div className={`p-4 rounded-xl flex items-center justify-between shadow-xl transition-all border ${
                alertMsg.type === 'error' ? 'bg-red-500/10 border-red-500/20 text-red-300' : 
                alertMsg.type === 'warning' ? 'bg-amber-500/10 border-amber-500/20 text-amber-300' :
                alertMsg.type === 'info' ? 'bg-blue-500/10 border-blue-500/20 text-blue-300' :
                'bg-brand-500/10 border-brand-500/20 text-brand-300'
              }`}>
                <div className="flex items-center">
                  <Icon name={
                    alertMsg.type === 'error' ? 'alert-triangle' : 
                    alertMsg.type === 'warning' ? 'alert-circle' :
                    alertMsg.type === 'info' ? 'info' :
                    'check-circle'
                  } className="w-5 h-5 mr-3 flex-shrink-0" />
                  <span className="text-sm font-medium">{alertMsg.text}</span>
                </div>
                <button onClick={() => setAlertMsg({ type: '', text: '' })} className="hover:opacity-75 pl-3">
                  <Icon name="x" className="w-4 h-4" />
                </button>
              </div>
            )}

            {activeTab === "dashboard" && (
              <>
                {/* Glowing warning banner for 200+ matched services */}
                {matchResults && (metrics.existing >= 200) && (
              <div className="glass-panel p-6 rounded-2xl border-emerald-500/20 bg-emerald-950/15 shadow-2xl flex flex-col md:flex-row items-start md:items-center justify-between gap-6 animate-slide-up">
                <div className="flex items-center gap-4">
                  <div className="bg-emerald-500/15 p-3 rounded-full border border-emerald-500/30 text-emerald-400 shadow-[0_0_15px_rgba(16,185,129,0.25)]">
                    <Icon name="shield-check" className="w-8 h-8" />
                  </div>
                  <div>
                    <h4 className="text-lg font-display font-bold text-emerald-400">High-Volume Master Match Detected (&ge; 200 Existing Services)</h4>
                    <p className="text-xs text-slate-400 mt-1 max-w-2xl">
                      More than 200 services from your JSON file already exist in the system master list ({metrics.existing} existing services matched). 
                      We have successfully verified these entries. Below, you can see the {metrics.new} non-existing services that need to be created.
                    </p>
                  </div>
                </div>
                <div className="flex-shrink-0 flex gap-3">
                  <span className="px-4 py-2 rounded-xl bg-emerald-950/60 border border-emerald-800/30 text-emerald-400 text-xs font-bold font-mono">
                    Already Existing: {metrics.existing}
                  </span>
                  <span className="px-4 py-2 rounded-xl bg-rose-950/60 border border-rose-800/30 text-rose-400 text-xs font-bold font-mono">
                    Needs Creation: {metrics.new}
                  </span>
                </div>
              </div>
            )}

            {/* Top Slim Controls Header */}
            <section className="glass-panel p-4 rounded-xl flex flex-col md:flex-row md:items-center justify-between gap-6 shadow-lg border border-white/5">
              <div className="flex items-center gap-2">
                <Icon name="sliders" className="w-4 h-4 text-teal-400" />
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Similarity Matching Threshold:</span>
                <span className="text-teal-400 text-sm font-mono font-bold bg-teal-950/40 px-2 py-0.5 border border-teal-800/30 rounded">{fuzzyThreshold}</span>
                <input 
                  type="range" 
                  min="0.50" 
                  max="1.00" 
                  step="0.05" 
                  value={fuzzyThreshold} 
                  onChange={(e) => setFuzzyThreshold(parseFloat(e.target.value))}
                  className="w-44 h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-teal-400 ml-4"
                />
              </div>

              <div className="flex items-center gap-4">
                {matchResults && (
                  <div className="flex space-x-2 text-xs font-mono">
                    <span className="text-slate-400">Total: <strong className="text-white">{metrics.total}</strong></span>
                    <span className="text-slate-600">|</span>
                    <span className="text-emerald-400">Existing: <strong>{metrics.existing}</strong></span>
                    <span className="text-slate-600">|</span>
                    <span className="text-rose-400">New / To Add: <strong>{metrics.new}</strong></span>
                  </div>
                )}
                
                <button 
                  onClick={runMatchingProcess}
                  disabled={isMatching || jsonParsedData === null}
                  className="bg-gradient-to-r from-teal-500 to-emerald-500 hover:from-teal-400 hover:to-emerald-400 text-white font-display font-semibold px-6 py-2.5 rounded-lg shadow-md shadow-teal-500/10 transition-all flex items-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed text-sm"
                >
                  {isMatching ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      Standardizing...
                    </>
                  ) : (
                    <>
                      <Icon name="play" className="w-4 h-4 fill-current" />
                      Standardize Service Names
                    </>
                  )}
                </button>
              </div>
            </section>

            {/* --- The Four Boxes Layout --- */}
            <section className="grid grid-cols-1 lg:grid-cols-2 gap-8 flex-grow">
              
              {/* === BOX 1 (Top Left): Input JSON Paste Space === */}
              <div className="glass-panel p-5 rounded-2xl flex flex-col gap-3 min-h-[420px]">
                <div className="flex justify-between items-center border-b border-white/5 pb-3">
                  <h3 className="text-md font-display font-bold text-slate-200 flex items-center gap-2">
                    <span className="w-4 h-4 rounded-lg bg-teal-500/20 text-teal-400 flex items-center justify-center font-sans text-xs">1</span>
                    JSON Database Services Input
                  </h3>
                  <div className="flex items-center space-x-3">
                    {jsonFileName && (
                      <span className="text-[10px] text-teal-400 bg-teal-950/40 border border-teal-800/30 px-2 py-0.5 rounded font-mono truncate max-w-[120px]" title={jsonFileName}>
                        {jsonFileName}
                      </span>
                    )}
                    <span className="text-[10px] font-bold px-2 py-1 rounded bg-slate-900 border border-white/5 text-slate-400 font-mono">
                      Services: <strong className="text-teal-400">{jsonCount}</strong>
                    </span>
                    <button 
                      onClick={() => setMaximizedBox('box1')}
                      className="text-slate-400 hover:text-white p-1 rounded hover:bg-white/5 transition-colors"
                      title="Expand to Full Screen"
                    >
                      <Icon name="maximize" className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                {/* Upload drag zone */}
                <div 
                  onDragOver={handleJsonDragOver}
                  onDragLeave={handleJsonDragLeave}
                  onDrop={handleJsonDrop}
                  className={`border border-dashed border-slate-800 rounded-xl py-3 flex flex-col items-center justify-center text-center cursor-pointer transition-all duration-200 ${dragOverJson ? 'dropzone-active' : 'hover:border-slate-700 hover:bg-slate-800/5'}`}
                  onClick={() => fileInputJsonRef.current.click()}
                >
                  <input 
                    type="file" 
                    ref={fileInputJsonRef}
                    className="hidden" 
                    accept=".json,application/json" 
                    onChange={handleJsonUpload}
                  />
                  <p className="text-[10px] font-semibold text-slate-400 flex items-center gap-1.5">
                    <Icon name="file-json" className="w-4 h-4 text-teal-400" />
                    Drag & Drop JSON file or click to browse
                  </p>
                </div>

                <div className="flex-grow flex flex-col">
                  <textarea 
                    value={jsonRawText}
                    onChange={handleJsonTextareaChange}
                    className={`glass-input font-mono text-[11px] p-3 rounded-xl flex-grow resize-none shadow-inner w-full h-[220px] ${jsonError ? 'border-rose-500/40 focus:border-rose-500' : ''}`}
                    placeholder={`Paste database JSON configurations here. Handles standard arrays and consecutive MongoDB lines:\n{\n    "service": "AC Maintenance Required",\n    "type": "COMPLAINT",\n    "department": "ENGINEERING"\n}\n{\n    "service": "TV Assistance Required",\n    "type": "REQUEST"\n}`}
                  />
                  {jsonError && (
                    <div className="text-rose-400 text-[10px] font-mono mt-1.5 border border-rose-900/30 p-2 rounded bg-rose-950/10 flex items-start gap-1">
                      <Icon name="alert-circle" className="w-3.5 h-3.5 flex-shrink-0 mt-0.5" />
                      <span><strong>Format Alert:</strong> {jsonError}</span>
                    </div>
                  )}
                </div>
              </div>

              {/* === BOX 2 (Top Right): Converted Standardized Output JSON === */}
              <div className="glass-panel p-5 rounded-2xl flex flex-col gap-3 min-h-[420px]">
                <div className="flex justify-between items-center border-b border-white/5 pb-3">
                  <h3 className="text-md font-display font-bold text-slate-200 flex items-center gap-2">
                    <span className="w-4 h-4 rounded-lg bg-blue-500/20 text-blue-400 flex items-center justify-center font-sans text-xs">2</span>
                    Standardized JSON Output
                  </h3>
                  <div className="flex items-center space-x-2">
                    {matchResults && (
                      <div className="flex items-center space-x-1">
                        <button 
                          onClick={copyConvertedJsonToClipboard}
                          className="bg-dark-800 hover:bg-dark-700 text-slate-300 px-2.5 py-1 rounded border border-slate-800 hover:border-slate-700 text-[10px] font-semibold flex items-center gap-1 transition-all"
                        >
                          <Icon name="copy" className="w-3 h-3" /> Copy
                        </button>
                        <button 
                          onClick={downloadConvertedJson}
                          className="bg-teal-600 hover:bg-teal-500 text-white px-2.5 py-1 rounded border border-teal-500/50 text-[10px] font-semibold flex items-center gap-1 transition-all"
                        >
                          <Icon name="download" className="w-3 h-3" /> Download
                        </button>
                      </div>
                    )}
                    <button 
                      onClick={() => setMaximizedBox('box2')}
                      className="text-slate-400 hover:text-white p-1 rounded hover:bg-white/5 transition-colors ml-1"
                      title="Expand to Full Screen"
                    >
                      <Icon name="maximize" className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                <div className="flex-grow bg-dark-950/60 p-4 border border-white/5 rounded-xl overflow-y-auto max-h-[290px] min-h-[250px] relative">
                  {matchResults ? (
                    <pre className="font-mono text-[11px] text-emerald-300 whitespace-pre-wrap select-all">
                      {(() => {
                        const convertedData = matchResults.map(res => {
                          if (typeof res.originalItem === 'string') {
                            return res.standardizedName;
                          } else if (res.originalItem && typeof res.originalItem === 'object') {
                            const newItem = { ...res.originalItem };
                            newItem.service = res.standardizedName;
                            return newItem;
                          } else {
                            return { service: res.standardizedName };
                          }
                        });

                        const isOriginalNdjson = !jsonRawText.trim().startsWith('[');
                        return isOriginalNdjson 
                          ? convertedData.map(item => JSON.stringify(item)).join('\\n')
                          : JSON.stringify(convertedData, null, 2);
                      })()}
                    </pre>
                  ) : (
                    <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-6 text-slate-500 text-xs italic">
                      <Icon name="file-json" className="w-8 h-8 mb-2 opacity-30" />
                      Pasted JSON converted standard services will appear here after clicking "Standardize Service Names" above.
                    </div>
                  )}
                </div>
              </div>

              {/* === BOX 3 (Bottom Left): Converted Already Existing Services === */}
              <div className="glass-panel p-5 rounded-2xl flex flex-col gap-3 min-h-[460px]">
                <div className="flex justify-between items-center border-b border-white/5 pb-3">
                  <h3 className="text-md font-display font-bold text-slate-200 flex items-center gap-2">
                    <span className="w-4 h-4 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center font-sans text-xs">3</span>
                    Already Existing Services
                  </h3>
                  <div className="flex items-center space-x-2">
                    {matchResults && (
                      <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-950/40 border border-emerald-800/30 text-emerald-400">
                        Already Standard: {metrics.existing}
                      </span>
                    )}
                    <button 
                      onClick={() => setMaximizedBox('box3')}
                      className="text-slate-400 hover:text-white p-1 rounded hover:bg-white/5 transition-colors"
                      title="Expand to Full Screen"
                    >
                      <Icon name="maximize" className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                {/* Box 3 search filter & Select All controls */}
                {matchResults && (
                  <div className="flex flex-col gap-2">
                    <div className="flex justify-between items-center text-[10px]">
                      <span className="text-slate-400">Check off services already in the database:</span>
                      <div className="flex gap-2 items-center">
                        <button onClick={selectAllExisting} className="text-teal-400 hover:text-teal-300 font-bold">Check All</button>
                        <span className="text-slate-700">|</span>
                        <button onClick={deselectAllExisting} className="text-rose-400 hover:text-rose-300 font-bold">Uncheck All</button>
                        <span className="text-slate-700">|</span>
                        <button onClick={syncExistingToSlaTable} className="text-emerald-400 hover:text-emerald-300 font-extrabold flex items-center gap-1 bg-emerald-950/40 border border-emerald-800/30 rounded px-2 py-0.5">
                          🔄 Sync to SLA Table ({selectedExisting.size})
                        </button>
                      </div>
                    </div>
                    <div className="relative">
                      <span className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
                        <Icon name="search" className="w-3.5 h-3.5" />
                      </span>
                      <input 
                        type="text" 
                        placeholder="Search existing services list..." 
                        value={existingSearchTerm}
                        onChange={(e) => setExistingSearchTerm(e.target.value)}
                        className="glass-input text-[11px] pl-9 pr-4 py-1.5 rounded-lg w-full bg-dark-950"
                      />
                    </div>
                  </div>
                )}

                <div className="flex-grow overflow-y-auto border border-white/5 rounded-xl bg-dark-950/40 p-2 max-h-[310px] min-h-[200px] relative">
                  {matchResults ? (
                    filteredExistingServices.length > 0 ? (
                      <div className="flex flex-col gap-1.5">
                        {filteredExistingServices.map((res, idx) => (
                          <div key={idx} className="p-2.5 rounded bg-dark-900/50 border border-white/[0.02] flex gap-2.5 items-start text-xs hover:border-white/5 transition-all">
                            <input 
                              type="checkbox"
                              checked={selectedExisting.has(res.standardizedName)}
                              onChange={() => toggleExisting(res.standardizedName)}
                              className="w-3.5 h-3.5 mt-0.5 rounded border-slate-700 bg-slate-900 text-teal-500 focus:ring-teal-500 focus:ring-offset-dark-950 cursor-pointer accent-teal-500 flex-shrink-0"
                            />
                            <div className="flex-grow flex flex-col gap-1 min-w-0">
                              <div className="flex items-center justify-between font-semibold">
                                <span className="text-slate-200 truncate" title="Original pasted name">{res.originalName}</span>
                                <span className="text-emerald-400 font-mono text-[9px] font-bold px-1 py-0.5 rounded bg-emerald-950/30 border border-emerald-800/20 ml-2" title="Similarity Score">
                                  {res.matchScore === 1.0 ? "Exact" : res.matchScore}
                                </span>
                              </div>
                              <div className="text-[10px] text-slate-500 flex items-center gap-1 mt-0.5">
                                <Icon name="check-square" className="w-3 h-3 text-teal-400 flex-shrink-0" />
                                <span className="text-slate-400 font-bold">Standard Name:</span>
                                <span className="text-teal-300 font-mono truncate">{res.standardizedName}</span>
                              </div>
                              {(() => {
                                const meta = getServiceMetadata(res.standardizedName);
                                return (
                                  <div className="flex flex-wrap gap-1.5 mt-1.5 pb-0.5">
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-teal-400 font-bold uppercase">
                                      Type: {meta.type}
                                    </span>
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-emerald-400 font-bold">
                                      SLA: {meta.sla} Min
                                    </span>
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-blue-400 font-semibold truncate max-w-[150px]" title={meta.department}>
                                      Dept: {meta.department}
                                    </span>
                                  </div>
                                );
                              })()}
                              {res.isDuplicate && (
                                <div className="text-[9px] text-orange-400 font-semibold mt-0.5 flex items-center gap-1">
                                  <Icon name="alert-triangle" className="w-2.5 h-2.5" />
                                  Duplicate map detected
                                </div>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="absolute inset-0 flex items-center justify-center text-center p-6 text-slate-500 text-xs italic">
                        No matching existing standard services.
                      </div>
                    )
                  ) : (
                    <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-6 text-slate-500 text-xs italic">
                      <Icon name="shield-check" className="w-8 h-8 mb-2 opacity-30" />
                      Standard matches (exact & fuzzy) will appear here after clicking "Standardize".
                    </div>
                  )}
                </div>
              </div>

              {/* === BOX 4 (Bottom Right): Services to be Added (Unmatched) === */}
              <div className="glass-panel p-5 rounded-2xl flex flex-col gap-3 min-h-[460px]">
                <div className="flex justify-between items-center border-b border-white/5 pb-3">
                  <h3 className="text-md font-display font-bold text-slate-200 flex items-center gap-2">
                    <span className="w-4 h-4 rounded-lg bg-rose-500/20 text-rose-400 flex items-center justify-center font-sans text-xs">4</span>
                    Services to be Added in Software (New)
                  </h3>
                  <div className="flex items-center space-x-2">
                    {matchResults && (
                      <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-rose-950/40 border border-rose-800/30 text-rose-400 animate-pulse-subtle">
                        Needs Creation: {metrics.new}
                      </span>
                    )}
                    <button 
                      onClick={() => setMaximizedBox('box4')}
                      className="text-slate-400 hover:text-white p-1 rounded hover:bg-white/5 transition-colors"
                      title="Expand to Full Screen"
                    >
                      <Icon name="maximize" className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                {/* Box 4 search filter & Select All controls */}
                {matchResults && (
                  <div className="flex flex-col gap-2">
                    <div className="flex justify-between items-center text-[10px]">
                      <span className="text-slate-400">Check off missing services to mark as added:</span>
                      <div className="flex gap-2 items-center">
                        <button onClick={selectAllNew} className="text-rose-400 hover:text-rose-300 font-bold">Check All</button>
                        <span className="text-slate-700">|</span>
                        <button onClick={deselectAllNew} className="text-slate-400 hover:text-white font-bold">Uncheck All</button>
                        <span className="text-slate-700">|</span>
                        <button onClick={syncNewToSlaTable} className="text-emerald-400 hover:text-emerald-300 font-extrabold flex items-center gap-1 bg-emerald-950/40 border border-emerald-800/30 rounded px-2 py-0.5">
                          🔄 Sync to SLA Table ({selectedNew.size})
                        </button>
                      </div>
                    </div>
                    <div className="relative">
                      <span className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
                        <Icon name="search" className="w-3.5 h-3.5" />
                      </span>
                      <input 
                        type="text" 
                        placeholder="Search services to be added..." 
                        value={newSearchTerm}
                        onChange={(e) => setNewSearchTerm(e.target.value)}
                        className="glass-input text-[11px] pl-9 pr-4 py-1.5 rounded-lg w-full bg-dark-950"
                      />
                    </div>
                  </div>
                )}

                <div className="flex-grow overflow-y-auto border border-white/5 rounded-xl bg-dark-950/40 p-2 max-h-[310px] min-h-[200px] relative">
                  {matchResults ? (
                    filteredNewServices.length > 0 ? (
                      <div className="flex flex-col gap-1.5">
                        {filteredNewServices.map((stdName, idx) => (
                          <div key={idx} className="p-2.5 rounded bg-rose-950/10 border border-rose-900/10 flex gap-2.5 items-start text-xs hover:border-rose-900/20 transition-all">
                            <input 
                              type="checkbox"
                              checked={selectedNew.has(stdName)}
                              onChange={() => toggleNew(stdName)}
                              className="w-3.5 h-3.5 mt-0.5 rounded border-slate-700 bg-slate-900 text-rose-500 focus:ring-rose-500 focus:ring-offset-dark-950 cursor-pointer accent-rose-500 flex-shrink-0"
                            />
                            <div className="flex-grow flex flex-col gap-1 min-w-0">
                              <div className="flex items-center justify-between font-semibold">
                                <span className="text-rose-300 font-bold truncate pr-2" title="Missing standard service to add">{stdName}</span>
                                {manuallyApprovedNew.has(stdName.toLowerCase()) ? (
                                  <span className="text-emerald-400 font-mono text-[9px] font-bold px-1.5 py-0.5 rounded bg-emerald-950/40 border border-emerald-800/20 uppercase flex-shrink-0 flex items-center gap-1">
                                    Approved
                                    <button 
                                      onClick={(e) => { e.stopPropagation(); disapproveNewService(stdName); }}
                                      className="text-rose-400 hover:text-rose-300 font-bold ml-1 font-sans cursor-pointer focus:outline-none"
                                      title="Move back to Potential Duplicates"
                                    >
                                      ✕
                                    </button>
                                  </span>
                                ) : (
                                  <span className="text-rose-400 font-mono text-[9px] font-bold px-1.5 py-0.5 rounded bg-rose-950/40 border border-rose-800/20 uppercase flex-shrink-0">
                                    Missing
                                  </span>
                                )}
                              </div>
                              <div className="text-[10px] text-slate-500 flex items-center justify-between mt-1">
                                <div>
                                  <span className="text-slate-400">Status:</span> <strong className="text-slate-300">Standard Service</strong>
                                </div>
                                <div className="text-rose-400/70 font-semibold">
                                  Needs Creation
                                </div>
                              </div>
                              {(() => {
                                const meta = getServiceMetadata(stdName);
                                return (
                                  <div className="flex flex-wrap gap-1.5 mt-1.5 pb-0.5">
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-teal-400 font-bold uppercase">
                                      Type: {meta.type}
                                    </span>
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-emerald-400 font-bold">
                                      SLA: {meta.sla} Min
                                    </span>
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-blue-400 font-semibold truncate max-w-[150px]" title={meta.department}>
                                      Dept: {meta.department}
                                    </span>
                                  </div>
                                );
                              })()}
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="absolute inset-0 flex items-center justify-center text-center p-6 text-slate-500 text-xs italic">
                        All pasted services already exist in standard system! No new entries need to be added.
                      </div>
                    )
                  ) : (
                    <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-6 text-slate-500 text-xs italic">
                      <Icon name="x-circle" className="w-8 h-8 mb-2 opacity-30" />
                      Services that do not match the system master (new services) will appear here after clicking "Standardize".
                    </div>
                  )}
                </div>
              </div>

              {/* === BOX 6 (Small / Expandable): Similar Services / Potential Duplicates === */}
              <div className="glass-panel p-5 rounded-2xl flex flex-col gap-3 border-amber-500/20 bg-amber-950/5 relative min-h-[220px] lg:col-span-2 shadow-lg">
                <div className="flex justify-between items-center border-b border-white/5 pb-2">
                  <h3 className="text-sm font-display font-bold text-slate-200 flex items-center gap-2">
                    <span className="w-4 h-4 rounded-lg bg-amber-500/20 text-amber-400 flex items-center justify-center font-sans text-[10px]">6</span>
                    Similar Services / Potential Duplicates (Excluded from New)
                  </h3>
                  <div className="flex items-center space-x-2">
                    {matchResults && (
                      <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-amber-950/40 border border-amber-800/30 text-amber-400 font-mono">
                        Potential Duplicates: {similarDuplicateServices.length}
                      </span>
                    )}
                    <button 
                      onClick={() => setMaximizedBox('box6')}
                      className="text-slate-400 hover:text-white p-1 rounded hover:bg-white/5 transition-colors"
                      title="Expand to Full Screen"
                    >
                      <Icon name="maximize" className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
                
                {matchResults && (
                  <div className="flex flex-col gap-2">
                    <div className="flex justify-between items-center text-[10px]">
                      <span className="text-slate-400 font-semibold text-amber-400/90 flex items-center gap-1">
                        <Icon name="alert-triangle" className="w-3 h-3 text-amber-400" />
                        Excluded from New Services by default. Check any standard service to force-add:
                      </span>
                      <div className="flex gap-2 items-center">
                        <button onClick={selectAllSimilar} className="text-amber-400 hover:text-amber-300 font-bold">Check All</button>
                        <span className="text-slate-700">|</span>
                        <button onClick={deselectAllSimilar} className="text-slate-400 hover:text-white font-bold">Uncheck All</button>
                      </div>
                    </div>
                    <div className="relative">
                      <span className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
                        <Icon name="search" className="w-3.5 h-3.5" />
                      </span>
                      <input 
                        type="text" 
                        placeholder="Search similar services by candidate standard name or existing database name..." 
                        value={similarSearchTerm}
                        onChange={(e) => setSimilarSearchTerm(e.target.value)}
                        className="glass-input text-[11px] pl-9 pr-4 py-1.5 rounded-lg w-full bg-dark-950"
                      />
                    </div>
                  </div>
                )}

                <div className="flex-grow overflow-y-auto border border-white/5 rounded-xl bg-dark-950/40 p-2 max-h-[160px] min-h-[100px] relative">
                  {matchResults ? (
                    filteredSimilarServices.length > 0 ? (
                      <div className="flex flex-col gap-1.5">
                        {filteredSimilarServices.map((dup, idx) => (
                          <div key={idx} className="p-2.5 rounded bg-amber-950/10 border border-amber-900/10 flex gap-2.5 items-start text-xs hover:border-amber-900/20 transition-all">
                            <input 
                              type="checkbox"
                              checked={selectedNew.has(dup.standardName)}
                              onChange={() => toggleNew(dup.standardName)}
                              className="w-3.5 h-3.5 mt-0.5 rounded border-slate-700 bg-slate-900 text-amber-500 focus:ring-amber-500 focus:ring-offset-dark-950 cursor-pointer accent-amber-500 flex-shrink-0"
                            />
                            <div className="flex-grow flex flex-col gap-1 min-w-0">
                              <div className="flex items-center justify-between font-semibold">
                                <span className="text-amber-300 font-bold truncate pr-2" title="Duplicate candidate standard service">{dup.standardName}</span>
                                <span className="text-amber-400 font-mono text-[9px] font-bold px-1.5 py-0.5 rounded bg-amber-950/40 border border-amber-800/20 uppercase flex-shrink-0">
                                  Potential Duplicate
                                </span>
                              </div>
                              <div className="text-[10px] text-slate-400 mt-1">
                                <span className="text-slate-500 font-semibold">Similar to existing:</span> <strong className="text-slate-300">{dup.similarTo.map(s => s.existingName).join(', ')}</strong>
                              </div>
                              <div className="text-[10px] text-amber-400/80 italic mt-0.5">
                                Reason: {dup.similarTo.map(s => s.reason).join(' | ')}
                              </div>
                              {(() => {
                                const meta = getServiceMetadata(dup.standardName);
                                return (
                                  <div className="flex flex-wrap items-center gap-1.5 mt-1.5 pb-0.5 w-full">
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-teal-400 font-bold uppercase">
                                      Type: {meta.type}
                                    </span>
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-emerald-400 font-bold">
                                      SLA: {meta.sla} Min
                                    </span>
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-blue-400 font-semibold truncate max-w-[110px]" title={meta.department}>
                                      Dept: {meta.department}
                                    </span>
                                    <button 
                                      onClick={() => approveNewService(dup.standardName)}
                                      className="px-2 py-0.5 rounded bg-emerald-950/40 hover:bg-emerald-900/50 border border-emerald-500/30 text-[8.5px] font-bold text-emerald-400 flex items-center gap-1 transition-all ml-auto cursor-pointer focus:outline-none"
                                      title="Mark as distinct service and move to new services box"
                                    >
                                      🔓 Move to New
                                    </button>
                                  </div>
                                );
                              })()}
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="absolute inset-0 flex items-center justify-center text-center p-6 text-slate-500 text-xs italic">
                        No potential duplicates detected! All unmatched standard services are distinct.
                      </div>
                    )
                  ) : (
                    <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-6 text-slate-500 text-xs italic">
                      <Icon name="alert-triangle" className="w-8 h-8 mb-2 opacity-30 text-amber-400" />
                      Potential duplicates (similar to existing services) will appear here after clicking "Standardize".
                    </div>
                  )}
                </div>
              </div>

              {/* === BOX 5 (Small / Expandable): Combined Audit List === */}
              <div className="glass-panel p-5 rounded-2xl flex flex-col gap-3 border-teal-500/10 bg-teal-950/5 relative min-h-[160px] lg:col-span-2">
                <div className="flex justify-between items-center border-b border-white/5 pb-2">
                  <h3 className="text-sm font-display font-bold text-slate-200 flex items-center gap-2">
                    <span className="w-4 h-4 rounded-lg bg-teal-500/20 text-teal-400 flex items-center justify-center font-sans text-[10px]">5</span>
                    Final Database Services Audit (Combined List)
                  </h3>
                  <div className="flex items-center space-x-2">
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-slate-900 border border-white/5 text-slate-400 font-mono">
                      Final Total: <strong className="text-teal-400">{combinedServicesList.length}</strong>
                    </span>
                    <button 
                      onClick={() => setMaximizedBox('box5')}
                      className="text-slate-400 hover:text-white p-1 rounded hover:bg-white/5 transition-colors"
                      title="Expand to Full Screen"
                    >
                      <Icon name="maximize" className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 py-1">
                  <p className="text-xs text-slate-400">
                    This lists all unique services that will reside in your database once matching renames are executed and your selected new services are added.
                    <span className="text-slate-500 block mt-0.5">
                      ({selectedExisting.size} of {existingServicesList.length} existing checked + {selectedNew.size} of {filteredMissingStandardServices.length + similarDuplicateServices.length} new/similar checked)
                    </span>
                  </p>
                  
                  {matchResults && (
                    <div className="flex gap-2">
                      <button 
                        onClick={() => {
                          navigator.clipboard.writeText(JSON.stringify(combinedServicesList, null, 2));
                          showAlert('success', 'Combined services array copied to clipboard!');
                        }}
                        className="bg-dark-800 hover:bg-dark-700 text-slate-300 px-2.5 py-1 rounded border border-slate-800 text-[10px] font-semibold flex items-center gap-1 transition-all"
                      >
                        <Icon name="copy" className="w-3 h-3" /> Copy Array
                      </button>
                      <button 
                        onClick={() => setMaximizedBox('box5')}
                        className="bg-teal-600/20 hover:bg-teal-600/30 text-teal-300 border border-teal-500/20 px-2.5 py-1 rounded text-[10px] font-semibold flex items-center gap-1 transition-all"
                      >
                        <Icon name="maximize" className="w-3 h-3" /> View & Audit List
                      </button>
                    </div>
                  )}
                </div>

                {matchResults ? (
                  <div className="bg-dark-950/60 p-2.5 border border-white/5 rounded-lg overflow-y-auto max-h-[80px] text-left">
                    <div className="text-[10px] font-mono text-slate-400 select-all truncate">
                      {JSON.stringify(combinedServicesList)}
                    </div>
                  </div>
                ) : (
                  <div className="text-center text-slate-500 text-xs italic py-2">
                    Combined database audit list will appear here after clicking "Standardize".
                  </div>
                )}
              </div>

              {/* === BOX 7: Property-wise Master SLA Ledger === */}
              <div className="glass-panel p-5 rounded-2xl flex flex-col gap-3 min-h-[300px] lg:col-span-2 border-brand-500/10 bg-slate-950/20 relative">
                <div className="flex justify-between items-center border-b border-white/5 pb-2">
                  <h3 className="text-sm font-display font-bold text-slate-200 flex items-center gap-2">
                    <span className="w-4 h-4 rounded-lg bg-teal-500/20 text-teal-400 flex items-center justify-center font-sans text-[10px]">7</span>
                    Property Master SLA Ledger (Active Property: <span className="text-teal-400 font-semibold">{selectedProperty}</span>)
                  </h3>
                  <div className="flex items-center space-x-2">
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-slate-900 border border-white/5 text-slate-400 font-mono">
                      Master List: <strong className="text-teal-400">{filteredLedgerServices.length}</strong> / 496 Services
                    </span>
                    <button 
                      onClick={() => setMaximizedBox('box7')}
                      className="text-slate-400 hover:text-white p-1 rounded hover:bg-white/5 transition-colors"
                      title="Expand to Full Screen"
                    >
                      <Icon name="maximize" className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 py-1">
                  <p className="text-xs text-slate-400">
                    A comprehensive view of all 496 standard services showing their resolved SLA for property <span className="text-teal-400 font-semibold font-mono">{selectedProperty}</span>.
                  </p>
                  
                  <div className="flex gap-2 w-full sm:w-auto">
                    {/* Search Bar for Ledger */}
                    <div className="relative flex-grow sm:flex-grow-0">
                      <span className="absolute inset-y-0 left-0 flex items-center pl-2.5 pointer-events-none text-slate-500">
                        <Icon name="search" className="w-3 h-3" />
                      </span>
                      <input 
                        type="text" 
                        placeholder="Search ledger..." 
                        value={ledgerSearchTerm}
                        onChange={(e) => setLedgerSearchTerm(e.target.value)}
                        className="glass-input pl-8 pr-3 py-1 rounded-lg text-[11px] w-full sm:w-48 bg-dark-900/60 border-white/5 focus:ring-1 focus:ring-brand-500 text-slate-200"
                      />
                      {ledgerSearchTerm && (
                        <button 
                          onClick={() => setLedgerSearchTerm("")} 
                          className="absolute inset-y-0 right-0 flex items-center pr-2 text-slate-400 hover:text-white focus:outline-none"
                        >
                          ×
                        </button>
                      )}
                    </div>
                  </div>
                </div>

                {/* Box 7 Ledger Table */}
                <div className="overflow-y-auto max-h-[220px] border border-white/5 rounded-xl bg-dark-950/20">
                  <table className="w-full text-left text-xs border-collapse">
                    <thead>
                      <tr className="border-b border-white/5 text-slate-500 font-bold uppercase tracking-wider font-sans bg-dark-950/80 sticky top-0 z-10">
                        <th className="py-2.5 px-3 w-10 text-center">SNo</th>
                        <th className="py-2.5 px-3">Standard Service Name</th>
                        <th className="py-2.5 px-3 w-20 text-center">Type</th>
                        <th className="py-2.5 px-3 w-28">Department</th>
                        <th className="py-2.5 px-3 w-20 text-center">{selectedProperty} SLA</th>
                        <th className="py-2.5 px-3 w-28 text-center">DB Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/[0.02] text-slate-300 font-sans">
                      {filteredLedgerServices.length > 0 ? (
                        filteredLedgerServices.map((item, idx) => (
                          <tr key={idx} className="hover:bg-white/[0.01] transition-colors group">
                            <td className="py-2 px-1 font-mono text-center text-slate-500 select-none">{idx + 1}</td>
                            <td className="py-2 px-3 font-mono font-semibold text-teal-300 truncate max-w-[200px]" title={item.service}>{item.service}</td>
                            <td className="py-2 px-3 text-center">
                              <span className={`px-1.5 py-0.5 rounded text-[9px] font-bold ${
                                item.type === 'COMPLAINT' ? 'bg-rose-950/30 text-rose-400 border border-rose-900/20' :
                                item.type === 'REQUEST' ? 'bg-blue-950/30 text-blue-400 border border-blue-900/20' :
                                'bg-slate-800/40 text-slate-400 border border-slate-700/20'
                              }`}>
                                {item.type}
                              </span>
                            </td>
                            <td className="py-2 px-3 text-slate-400 font-semibold truncate max-w-[120px]" title={item.department}>{item.department}</td>
                            <td className="py-2 px-3 text-center font-mono font-bold text-emerald-400 bg-emerald-950/10 border-r border-emerald-900/20">
                              {item.sla} Min
                            </td>
                            <td className="py-2 px-3 text-center">
                              {item.isExisting ? (
                                <span className="px-1.5 py-0.5 rounded text-[9px] font-semibold bg-teal-950/40 border border-teal-800/30 text-teal-400" title="Matched to a service in uploaded JSON">
                                  Matched Existing
                                </span>
                              ) : (
                                <span className="px-1.5 py-0.5 rounded text-[9px] font-semibold bg-rose-950/30 border border-rose-900/20 text-rose-400/80" title="Service not present in uploaded JSON, needs to be created">
                                  Needs Creation (New)
                                </span>
                              )}
                            </td>
                          </tr>
                        ))
                      ) : (
                        <tr>
                          <td colSpan="6" className="py-12 text-center text-slate-500 italic">No services match the filter criteria.</td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>

            </section>

            {/* MongoDB Update Script Section */}
            {matchResults && (
              <section className="glass-panel p-6 rounded-2xl border-white/5 shadow-xl flex flex-col gap-4 animate-slide-up mt-6">
                <div className="flex justify-between items-center border-b border-white/5 pb-3">
                  <div className="flex items-center gap-2.5">
                    <div className="bg-teal-500/10 p-2 rounded-lg border border-teal-500/20 text-teal-400">
                      <Icon name="database" className="w-5 h-5" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="text-md font-display font-bold text-slate-200">MongoDB Database Standardisation Script</h3>
                        {mongoUpdateCount > 0 && (
                          <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-teal-950/40 border border-teal-800/30 text-teal-400">
                            Updates: {mongoUpdateCount} Services
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-400 mt-0.5">Execute this BulkWrite query in Studio 3T or Mongo Shell to rename and standardise services in your database.</p>
                    </div>
                  </div>
                  <button
                    onClick={() => {
                      navigator.clipboard.writeText(mongoUpdateQuery);
                      showAlert('success', 'MongoDB update script copied to clipboard!');
                    }}
                    className="bg-teal-600 hover:bg-teal-500 text-white px-3 py-1.5 rounded-lg border border-teal-500/50 text-xs font-semibold flex items-center gap-1.5 transition-all shadow-md"
                  >
                    <Icon name="copy" className="w-3.5 h-3.5" /> Copy MongoDB Query
                  </button>
                </div>

                {/* Site ID Common Controller */}
                <div className="bg-dark-950/40 p-4 border border-white/5 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div className="flex flex-col gap-1">
                    <span className="text-xs font-semibold text-slate-200 flex items-center gap-1.5 font-sans">
                      <span className="w-1.5 h-1.5 rounded-full bg-teal-400 animate-pulse"></span>
                      Common Database Site ID Filter
                    </span>
                    <span className="text-[10px] text-slate-500 leading-normal font-sans">
                      Updating this box dynamically modifies the <code>siteId</code> filter across all <code>updateMany</code> operations in the query.
                    </span>
                  </div>
                  <div className="flex items-center gap-2 w-full sm:w-auto font-sans">
                    <span className="text-[10px] font-mono font-semibold text-slate-400 bg-slate-900 border border-white/5 px-2.5 py-1.5 rounded-lg select-none">
                      siteId:
                    </span>
                    <input 
                      type="text"
                      value={dbSiteId}
                      onChange={(e) => setDbSiteId(e.target.value)}
                      placeholder="Enter MongoDB Site ID (Hex 24-char or string)"
                      className="bg-dark-950 border border-white/10 rounded-xl px-3 py-1.5 text-xs text-slate-200 placeholder-slate-600 focus:outline-none focus:ring-1 focus:ring-teal-500 focus:border-teal-500 font-mono transition-all w-full sm:w-72 font-semibold shadow-inner"
                    />
                  </div>
                </div>

                <div className="bg-dark-950/80 p-4 border border-white/5 rounded-xl max-h-[300px] overflow-y-auto relative">
                  <pre className="font-mono text-xs text-emerald-400 whitespace-pre-wrap select-all font-medium">
                    {mongoUpdateQuery}
                  </pre>
                </div>
                
                <div className="text-[10px] text-slate-500 flex items-center gap-1.5 pl-1.5 font-sans">
                  <Icon name="info" className="w-3.5 h-3.5 text-teal-400" />
                  <span>The script targets the <strong>siteId</strong> entered in the common filter box (auto-parsed initially from your pasted JSON). Ensure you are connected to the correct database (collection <code>work_order_service_preference</code>) before running.</span>
                </div>
              </section>
            )}

            {/* MongoDB SLA Update Script Section */}
            {matchResults && (
              <section className="glass-panel p-6 rounded-2xl border-white/5 shadow-xl flex flex-col gap-4 animate-slide-up mt-6">
                <div className="flex justify-between items-center border-b border-white/5 pb-3">
                  <div className="flex items-center gap-2.5">
                    <div className="bg-emerald-500/10 p-2 rounded-lg border border-emerald-500/20 text-emerald-400">
                      <Icon name="sliders" className="w-5 h-5" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="text-md font-display font-bold text-slate-200">MongoDB Database SLA Standardisation Script</h3>
                        {mongoSlaUpdateCount > 0 && (
                          <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-950/40 border border-emerald-800/30 text-emerald-400">
                            SLA Updates: {mongoSlaUpdateCount} Services
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-slate-400 mt-0.5 font-sans">Execute this BulkWrite query in Studio 3T or Mongo Shell to standardize SLA times property-wise.</p>
                    </div>
                  </div>
                  <button
                    onClick={() => {
                      navigator.clipboard.writeText(mongoSlaUpdateQuery);
                      showAlert('success', 'MongoDB SLA update script copied to clipboard!');
                    }}
                    className="bg-emerald-600 hover:bg-emerald-500 text-white px-3 py-1.5 rounded-lg border border-emerald-500/50 text-xs font-semibold flex items-center gap-1.5 transition-all shadow-md font-sans"
                  >
                    <Icon name="copy" className="w-3.5 h-3.5" /> Copy SLA Query
                  </button>
                </div>

                {/* SLA Configuration Controls (Property and Field Name selectors) */}
                <div className="bg-dark-950/40 p-4 border border-white/5 rounded-xl grid grid-cols-1 md:grid-cols-2 gap-6 font-sans">
                  
                  {/* Property Selector */}
                  <div className="flex flex-col gap-2">
                    <div className="flex flex-col gap-0.5">
                      <span className="text-xs font-semibold text-slate-200 flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                        Target Property SLA
                      </span>
                      <span className="text-[10px] text-slate-500">
                        Choose which property's SLA database to standardize services against.
                      </span>
                    </div>
                    <div className="relative">
                      <select 
                        value={slaQueryProperty}
                        onChange={(e) => setSlaQueryProperty(e.target.value)}
                        className="bg-dark-950 border border-white/10 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-1 focus:ring-emerald-500 focus:border-emerald-500 transition-all w-full font-sans font-semibold cursor-pointer select-dropdown-custom"
                      >
                        {PROPERTY_NAMES.map(prop => (
                          <option key={prop} value={prop}>{prop} Property</option>
                        ))}
                      </select>
                    </div>
                  </div>

                  {/* Database Field Name */}
                  <div className="flex flex-col gap-2">
                    <div className="flex flex-col gap-0.5">
                      <span className="text-xs font-semibold text-slate-200 flex items-center gap-1.5">
                        <Icon name="database" className="w-3.5 h-3.5 text-slate-400" />
                        Database SLA Field Name
                      </span>
                      <span className="text-[10px] text-slate-500">
                        Specify the name of the SLA property in your MongoDB collection.
                      </span>
                    </div>
                    <input 
                      type="text"
                      value={dbSlaFieldName}
                      onChange={(e) => setDbSlaFieldName(e.target.value)}
                      placeholder="e.g. sla, slaMinutes, tat"
                      className="bg-dark-950 border border-white/10 rounded-xl px-3 py-2 text-xs text-slate-200 placeholder-slate-600 focus:outline-none focus:ring-1 focus:ring-emerald-500 focus:border-emerald-500 font-mono transition-all w-full font-semibold shadow-inner"
                    />
                  </div>

                </div>

                <div className="bg-dark-950/80 p-4 border border-white/5 rounded-xl max-h-[300px] overflow-y-auto relative">
                  <pre className="font-mono text-xs text-emerald-400 whitespace-pre-wrap select-all font-medium">
                    {mongoSlaUpdateQuery}
                  </pre>
                </div>
                
                <div className="text-[10px] text-slate-500 flex items-center gap-1.5 pl-1.5 font-sans">
                  <Icon name="info" className="w-3.5 h-3.5 text-emerald-400" />
                  <span>The script resolves SLAs for the selected property from standard database. If a property SLA is missing, it falls back to base <strong>SLA (TAT)</strong>. Shared Site ID: <strong className="text-slate-400 font-mono">{dbSiteId}</strong>.</span>
                </div>
              </section>
            )}
          </>
        )}

        {/* === THE STANDARDIZATION SUMMARY & AUDIT TAB === */}
        {activeTab === "summary" && (
          <div className="flex flex-col gap-6 animate-slide-up w-full">
            
            {/* 1. Audit Metrics Cards */}
            {matchResults ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                
                {/* Card 1: Total Processed */}
                <div className="glass-panel p-5 rounded-2xl border-white/5 bg-slate-900/40 flex items-center justify-between">
                  <div>
                    <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Total Processed</span>
                    <h3 className="text-2xl font-display font-extrabold text-white mt-1">{metrics.total}</h3>
                    <p className="text-[10px] text-slate-400 mt-1">Unique services in input</p>
                  </div>
                  <div className="bg-slate-800/80 p-3 rounded-xl border border-slate-700/50 text-slate-300">
                    <Icon name="database" className="w-6 h-6" />
                  </div>
                </div>

                {/* Card 2: Perfect Matches */}
                <div className="glass-panel p-5 rounded-2xl border-white/5 bg-emerald-950/10 flex items-center justify-between">
                  <div>
                    <span className="text-[10px] uppercase font-bold text-emerald-500 tracking-wider">Perfect Matches</span>
                    <h3 className="text-2xl font-display font-extrabold text-emerald-400 mt-1">
                      {auditReportList.filter(item => item.action === "Perfect Match").length}
                    </h3>
                    <p className="text-[10px] text-slate-400 mt-1">
                      {((auditReportList.filter(item => item.action === "Perfect Match").length / (metrics.total || 1)) * 100).toFixed(1)}% of processed
                    </p>
                  </div>
                  <div className="bg-emerald-500/10 p-3 rounded-xl border border-emerald-500/20 text-emerald-400 shadow-[0_0_15px_rgba(16,185,129,0.1)]">
                    <Icon name="shield-check" className="w-6 h-6" />
                  </div>
                </div>

                {/* Card 3: Casing & Spelling Corrected */}
                <div className="glass-panel p-5 rounded-2xl border-white/5 bg-teal-950/10 flex items-center justify-between">
                  <div>
                    <span className="text-[10px] uppercase font-bold text-teal-500 tracking-wider">Corrected & Standardized</span>
                    <h3 className="text-2xl font-display font-extrabold text-teal-400 mt-1">
                      {auditReportList.filter(item => item.action === "Casing Corrected" || item.action === "Fuzzy Standardized").length}
                    </h3>
                    <p className="text-[10px] text-slate-400 mt-1">Spelling, casing, spaces fixed</p>
                  </div>
                  <div className="bg-teal-500/10 p-3 rounded-xl border border-teal-500/20 text-teal-400 shadow-[0_0_15px_rgba(20,184,166,0.1)]">
                    <Icon name="sliders" className="w-6 h-6" />
                  </div>
                </div>

                {/* Card 4: New Services Needed */}
                <div className="glass-panel p-5 rounded-2xl border-white/5 bg-rose-950/10 flex items-center justify-between">
                  <div>
                    <span className="text-[10px] uppercase font-bold text-rose-500 tracking-wider">New Services Added</span>
                    <h3 className="text-2xl font-display font-extrabold text-rose-400 mt-1">
                      {auditReportList.filter(item => item.action === "Needs Database Addition" || item.action === "Requires Software Creation").length}
                    </h3>
                    <p className="text-[10px] text-slate-400 mt-1">Checked missing master services</p>
                  </div>
                  <div className="bg-rose-500/10 p-3 rounded-xl border border-rose-500/20 text-rose-400 shadow-[0_0_15px_rgba(244,63,94,0.1)]">
                    <Icon name="alert-triangle" className="w-6 h-6" />
                  </div>
                </div>

              </div>
            ) : null}

            {/* 2. Audit Table panel */}
            <div className="glass-panel p-6 rounded-2xl flex flex-col gap-4 border-white/5 shadow-xl min-h-[500px]">
              
              {/* Table Controls */}
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/5 pb-4">
                <div>
                  <h3 className="text-lg font-display font-bold text-white">Standardization Audit Ledger</h3>
                  <p className="text-xs text-slate-400 mt-0.5">Comprehensive review of casing corrections, spacing problems, naming typos, and missing services.</p>
                </div>
                
                {matchResults && (
                  <div className="flex flex-col sm:flex-row gap-3">
                    {/* Search Input */}
                    <div className="relative w-full sm:w-64">
                      <span className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
                        <Icon name="search" className="w-4 h-4" />
                      </span>
                      <input 
                        type="text" 
                        placeholder="Search audit details..." 
                        value={summarySearchTerm}
                        onChange={(e) => setSummarySearchTerm(e.target.value)}
                        className="glass-input text-xs pl-10 pr-4 py-2 rounded-xl w-full bg-dark-950 border-white/10"
                      />
                    </div>

                    {/* Status Filter */}
                    <select
                      value={summaryFilterStatus}
                      onChange={(e) => setSummaryFilterStatus(e.target.value)}
                      className="glass-input text-xs px-3 py-2 rounded-xl bg-dark-950 border-white/10 text-slate-300"
                    >
                      <option value="all">All Actions</option>
                      <option value="corrected">Corrected Names only</option>
                      <option value="exact">Perfect Matches only</option>
                      <option value="new">Database Creation required</option>
                    </select>
                  </div>
                )}
              </div>

              {/* The Audit Table itself */}
              <div className="flex-grow overflow-x-auto relative">
                {matchResults ? (
                  filteredAuditReport.length > 0 ? (
                    <table className="w-full text-left text-xs border-collapse">
                      <thead>
                        <tr className="border-b border-white/5 text-slate-500 font-bold uppercase tracking-wider font-sans">
                          <th className="py-3 px-4">Source Category</th>
                          <th className="py-3 px-4">Original Name (Input)</th>
                          <th className="py-3 px-4">Standardized Name</th>
                          <th className="py-3 px-4">Conversion Action</th>
                          <th className="py-3 px-4">What Was Wrong / Audit Reason</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-white/[0.02]">
                        {filteredAuditReport.map((item, idx) => (
                          <tr key={idx} className="hover:bg-white/[0.01] transition-colors group">
                            <td className="py-3.5 px-4 font-semibold text-slate-500">
                              <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[10px] font-semibold border ${
                                item.source === "Pasted Database Input" 
                                  ? "bg-slate-900 border-white/5 text-slate-300" 
                                  : "bg-slate-900 border-white/5 text-slate-400"
                              }`}>
                                {item.source}
                              </span>
                            </td>
                            
                            <td className="py-3.5 px-4 font-mono font-medium text-slate-300 truncate max-w-[280px]" title={item.originalName}>
                              {item.originalName}
                            </td>
                            
                            <td className="py-3.5 px-4 font-mono font-medium text-teal-300 truncate max-w-[280px]" title={item.standardName}>
                              {item.standardName}
                            </td>
                            
                            <td className="py-3.5 px-4">
                              <span className={`inline-block px-2.5 py-1 rounded-lg border text-[10px] font-bold tracking-tight ${item.actionClass}`}>
                                {item.action}
                              </span>
                            </td>
                            
                            <td className="py-3.5 px-4 text-slate-400 font-sans leading-relaxed">
                              <div className="flex items-center gap-2">
                                {item.action !== "Perfect Match" ? (
                                  <Icon name="info" className="w-3.5 h-3.5 text-teal-500 flex-shrink-0" />
                                ) : (
                                  <Icon name="check-circle" className="w-3.5 h-3.5 text-emerald-500 flex-shrink-0" />
                                )}
                                <span>{item.verdict}</span>
                              </div>
                              {item.isDuplicate && (
                                <div className="text-[10px] text-orange-400 font-semibold mt-1 flex items-center gap-1">
                                  <Icon name="alert-triangle" className="w-3 h-3 flex-shrink-0" />
                                  Duplicate mapping exists for this target.
                                </div>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  ) : (
                    <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-12 text-slate-500 italic">
                      <Icon name="search" className="w-8 h-8 mb-2 opacity-30" />
                      No audit entries match the active search filters.
                    </div>
                  )
                ) : (
                  <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-12 text-slate-500 italic">
                    <Icon name="file-json" className="w-12 h-12 mb-3 opacity-20" />
                    <h4 className="text-sm font-bold text-slate-400 not-italic">Audit Report is Empty</h4>
                    <p className="text-xs text-slate-500 mt-1 max-w-sm">Please paste your database service names in the "Active Match Dashboard" tab and click "Standardize" to run the detailed audit analysis!</p>
                  </div>
                )}
              </div>

            </div>

          </div>
        )}
              </>
            ) : (
              /* === SLA TABLE MANAGER MODULE === */
              <div className="flex flex-col gap-6 animate-slide-up w-full">
                
                {/* Glow Banner Action Header */}
                <div className="glass-panel p-6 rounded-2xl border-white/5 bg-slate-900/40 flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6 shadow-2xl">
                  <div className="flex items-center gap-4">
                    <div className="bg-gradient-to-tr from-teal-600 to-emerald-400 p-3.5 rounded-2xl shadow-[0_0_15px_rgba(20,184,166,0.25)] text-white">
                      <Icon name="database" className="w-8 h-8" />
                    </div>
                    <div>
                      <h3 className="text-xl font-display font-extrabold text-white">SLA Table Worksheet & Syncer</h3>
                      <p className="text-xs text-slate-400 mt-1 max-w-2xl">
                        Create customized tables, edit any cell inline on both the user worksheet and standard reference tables. Automatically fuzzy correct names and fill missing SLA values from standard reference baselines, then export directly to Excel.
                      </p>
                    </div>
                  </div>
                  
                  {/* Actions control buttons */}
                  <div className="flex flex-wrap gap-3">
                    <button
                      onClick={handleCompareAndSync}
                      className="px-5 py-2.5 rounded-xl text-xs font-bold text-white bg-gradient-to-r from-teal-500 to-emerald-500 hover:from-teal-400 hover:to-emerald-400 flex items-center gap-2 transition-all shadow-[0_4px_15px_rgba(20,184,166,0.2)] hover:scale-[1.02] active:scale-[0.98]"
                    >
                      <Icon name="play" className="w-4 h-4 fill-current" />
                      Compare & Sync SLAs
                    </button>
                    
                    <button
                      onClick={handleExportToExcel}
                      className="px-5 py-2.5 rounded-xl text-xs font-bold text-white bg-dark-800 hover:bg-dark-700 border border-slate-700 hover:border-slate-600 flex items-center gap-2 transition-all hover:scale-[1.02] active:scale-[0.98] shadow-md"
                    >
                      <Icon name="download" className="w-4 h-4" />
                      Export to Excel (.xlsx)
                    </button>
                  </div>
                </div>

                {/* Optional Synchronization Report summary card */}
                {slaSyncSummary && (
                  <div className="glass-panel p-5 rounded-2xl border-emerald-500/20 bg-emerald-950/10 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 animate-slide-up">
                    <div className="flex items-center gap-3">
                      <div className="bg-emerald-500/15 p-2 rounded-xl text-emerald-400 border border-emerald-500/20">
                        <Icon name="shield-check" className="w-5 h-5" />
                      </div>
                      <div>
                        <h4 className="text-sm font-bold text-emerald-400">Worksheet Synchronization Complete</h4>
                        <p className="text-xs text-slate-400 mt-0.5">Fuzzy matching processed {slaSyncSummary.totalCompared} rows against standard reference library.</p>
                      </div>
                    </div>
                    <div className="flex gap-3 text-xs font-mono">
                      <span className="px-3 py-1.5 rounded-lg bg-teal-950/60 border border-teal-800/20 text-teal-400 font-bold">
                        Corrected Names: {slaSyncSummary.correctedNamesCount}
                      </span>
                      <span className="px-3 py-1.5 rounded-lg bg-emerald-950/60 border border-emerald-800/20 text-emerald-400 font-bold">
                        Auto-filled SLAs: {slaSyncSummary.filledCount}
                      </span>
                    </div>
                  </div>
                )}

                {/* Double Table Grid */}
                <div className="grid grid-cols-1 xl:grid-cols-2 gap-8 items-start">
                  
                  {/* LEFT: TABLE 1 - USER'S SLA WORKSHEET */}
                  <div className="glass-panel p-5 rounded-2xl border-white/5 bg-dark-900/20 flex flex-col gap-4 min-h-[550px]">
                    <div className="flex justify-between items-center border-b border-white/5 pb-3">
                      <div className="flex items-center gap-2">
                        <span className="w-5 h-5 rounded-lg bg-teal-500/10 text-teal-400 border border-teal-500/20 flex items-center justify-center font-sans text-xs font-bold">1</span>
                        <h4 className="text-sm font-display font-extrabold text-slate-200">Active SLA Worksheet</h4>
                      </div>
                      <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-slate-900 border border-white/5 text-slate-400">
                        Worksheet Rows: <strong className="text-teal-400">{userTableRows.filter(r => r.service.trim()).length}</strong>
                      </span>
                    </div>

                    {/* Presets & Bulk paste toggle controls */}
                    <div className="flex flex-wrap gap-2 items-center justify-between">
                      <div className="flex gap-2">
                        <button
                          onClick={() => {
                            // Preset
                            setUserTableRows([
                              createEmptySlaRow("AC coolling issues", "COMPLAINT", "", "ENGINEERING"),
                              createEmptySlaRow("Ac Operating Assistance", "REQUEST", "10", ""),
                              createEmptySlaRow("TV Assistance Required", "", "", ""),
                              createEmptySlaRow("Shower Maintenance Needed", "REQUEST", "0", ""),
                              createEmptySlaRow("Loose tap in bathroom", "COMPLAINT", "5", "ENGINEERING")
                            ]);
                            setSlaSyncSummary(null);
                            showAlert('info', 'Loaded sample preset with missing SLAs and slight name typos.');
                          }}
                          className="px-2.5 py-1.5 rounded-lg border border-slate-800 text-[10px] font-bold text-slate-400 hover:text-slate-200 bg-dark-950 hover:bg-slate-900 transition-all"
                        >
                          ⚡ Load Tester Presets
                        </button>
                        
                        <button
                          onClick={() => setIsPasteCollapsed(!isPasteCollapsed)}
                          className="px-2.5 py-1.5 rounded-lg border border-slate-800 text-[10px] font-bold text-slate-400 hover:text-slate-200 bg-dark-950 hover:bg-slate-900 transition-all flex items-center gap-1"
                        >
                          📋 Clipboard Bulk Paste {isPasteCollapsed ? '▼' : '▲'}
                        </button>
                      </div>

                      <div className="flex gap-2">
                        <button
                          onClick={() => {
                            setUserTableRows(prev => [...prev, createEmptySlaRow()]);
                          }}
                          className="px-2.5 py-1.5 rounded-lg bg-teal-600/10 hover:bg-teal-600/20 text-teal-400 border border-teal-500/20 text-[10px] font-bold transition-all"
                        >
                          + Add Row
                        </button>
                        <button
                          onClick={() => {
                            setUserTableRows([
                              createEmptySlaRow(),
                              createEmptySlaRow(),
                              createEmptySlaRow(),
                              createEmptySlaRow(),
                              createEmptySlaRow()
                            ]);
                            setSlaSyncSummary(null);
                            showAlert('info', 'Worksheet cleared.');
                          }}
                          className="px-2.5 py-1.5 rounded-lg bg-rose-600/10 hover:bg-rose-600/20 text-rose-400 border border-rose-500/20 text-[10px] font-bold transition-all"
                        >
                          🗑️ Clear Table
                        </button>
                      </div>
                    </div>

                    {/* Collapsible Clipboard Paste Textarea block */}
                    {!isPasteCollapsed && (
                      <div className="p-4 rounded-xl border border-white/5 bg-dark-950/60 flex flex-col gap-3 animate-slide-up">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Paste clipboard table data (Excel rows, Tab-separated, CSV or Pipe | delimited)</span>
                        <textarea
                          value={userPasteText}
                          onChange={(e) => setUserPasteText(e.target.value)}
                          rows={3}
                          placeholder={`Paste service rows here from your clipboard, for example:\nAC coolling issues\tCOMPLAINT\t\tENGINEERING\nShower Maintenance Needed\tREQUEST\t\t\nLoose tap in bathroom\tCOMPLAINT\t5\tENGINEERING`}
                          className="glass-input font-mono text-[10px] p-2.5 rounded-lg w-full h-[100px] resize-none"
                        />
                        <div className="flex gap-2">
                          <button
                            onClick={() => handleLoadPastedData(false)}
                            className="px-3 py-1.5 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-[10px] font-bold shadow-md transition-all"
                          >
                            Overwrite Worksheet
                          </button>
                          <button
                            onClick={() => handleLoadPastedData(true)}
                            className="px-3 py-1.5 rounded-lg bg-dark-800 hover:bg-dark-700 border border-slate-700 text-slate-300 text-[10px] font-bold transition-all"
                          >
                            Append to Worksheet
                          </button>
                        </div>
                      </div>
                    )}

                    {/* Worksheet Spreadsheet Grid */}
                    <div className="overflow-x-auto border border-white/5 rounded-xl bg-dark-950/20 min-h-[300px] max-h-[500px]">
                      <table className="w-full text-left text-xs border-collapse">
                        <thead>
                          <tr className="border-b border-white/5 text-slate-500 font-bold uppercase tracking-wider font-sans bg-dark-950/80 sticky top-0 z-10">
                            <th className="py-2.5 px-3 w-10 text-center">SNo</th>
                            <th className="py-2.5 px-3">Service Name</th>
                            <th className="py-2.5 px-3 w-28">Type</th>
                            <th className="py-2.5 px-3 w-24">SLA (TAT Min)</th>
                            <th className="py-2.5 px-3 w-36">Department</th>
                            <th className="py-2.5 px-3 w-12 text-center">Actions</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-white/[0.02]">
                          {userTableRows.map((row, idx) => (
                            <tr key={row.id} className="hover:bg-white/[0.01] transition-colors group">
                              
                              {/* S No */}
                              <td className="py-2 px-1 font-mono text-center text-slate-500 select-none">
                                {idx + 1}
                              </td>

                              {/* Service Name input */}
                              <td className="py-1 px-1">
                                <div className="relative flex items-center">
                                  <input
                                    type="text"
                                    value={row.service}
                                    onChange={(e) => handleUserCellEdit(row.id, 'service', e.target.value)}
                                    placeholder="e.g. AC cooling issues"
                                    className={`bg-transparent border-none w-full text-xs py-1.5 px-2 rounded focus:bg-dark-900/80 focus:ring-1 focus:ring-teal-500 transition-all font-mono ${
                                      row.isCorrected 
                                        ? 'text-teal-300 font-bold border-l-2 border-teal-500 pl-2 bg-teal-950/10' 
                                        : 'text-slate-300'
                                    }`}
                                  />
                                  {row.isCorrected && (
                                    <span 
                                      className="absolute right-2 px-1.5 py-0.5 rounded text-[8px] bg-teal-950/80 border border-teal-500/20 text-teal-400 font-bold cursor-help"
                                      title={`Standardized from: "${row.originalService}"`}
                                    >
                                      Corrected
                                    </span>
                                  )}
                                </div>
                              </td>

                              {/* Type dropdown input */}
                              <td className="py-1 px-1">
                                <select
                                  value={row.type}
                                  onChange={(e) => handleUserCellEdit(row.id, 'type', e.target.value)}
                                  className="bg-transparent border-none w-full text-xs py-1.5 px-1.5 rounded focus:bg-dark-900/80 focus:ring-1 focus:ring-teal-500 text-slate-300 transition-all cursor-pointer select-dropdown-custom"
                                >
                                  <option value="">-- Select --</option>
                                  <option value="COMPLAINT">COMPLAINT</option>
                                  <option value="REQUEST">REQUEST</option>
                                  <option value="COMMUNICATION">COMMUNICATION</option>
                                  <option value="UTILITY">UTILITY</option>
                                </select>
                              </td>

                              {/* SLA input */}
                              <td className="py-1 px-1">
                                <input
                                  type="text"
                                  value={row.sla}
                                  onChange={(e) => handleUserCellEdit(row.id, 'sla', e.target.value)}
                                  placeholder="Auto"
                                  className={`border-none w-full text-xs py-1.5 px-2 rounded focus:bg-dark-900/80 focus:ring-1 focus:ring-emerald-500 text-center font-mono transition-all ${
                                    row.isSlaFilled 
                                      ? 'text-emerald-300 font-bold bg-emerald-950/40 border border-emerald-500/30 shadow-[0_0_10px_rgba(16,185,129,0.15)] ring-1 ring-emerald-500/20' 
                                      : 'bg-transparent text-slate-300'
                                  }`}
                                />
                              </td>

                              {/* Department input */}
                              <td className="py-1 px-1">
                                <select
                                  value={row.department}
                                  onChange={(e) => handleUserCellEdit(row.id, 'department', e.target.value)}
                                  className="bg-transparent border-none w-full text-xs py-1.5 px-1.5 rounded focus:bg-dark-900/80 focus:ring-1 focus:ring-teal-500 text-slate-300 transition-all cursor-pointer select-dropdown-custom"
                                >
                                  <option value="ENGINEERING">ENGINEERING</option>
                                  <option value="HOUSEKEEPING">HOUSEKEEPING</option>
                                  <option value="FRONT OFFICE">FRONT OFFICE</option>
                                  <option value="FOOD & BEVERAGE">FOOD & BEVERAGE</option>
                                  <option value="SECURITY">SECURITY</option>
                                  <option value="IT">IT</option>
                                </select>
                              </td>

                              {/* Row delete action */}
                              <td className="py-1 px-1 text-center">
                                <button
                                  onClick={() => {
                                    setUserTableRows(prev => {
                                      const next = prev.filter(r => r.id !== row.id);
                                      return next.length === 0 ? [createEmptySlaRow()] : next;
                                    });
                                  }}
                                  className="text-slate-500 hover:text-rose-400 p-1.5 rounded hover:bg-rose-950/15 transition-all opacity-0 group-hover:opacity-100"
                                  title="Delete Row"
                                >
                                  <Icon name="x" className="w-3.5 h-3.5" />
                                </button>
                              </td>

                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  {/* RIGHT: TABLE 2 - STANDARD REFERENCE DATABASE */}
                  <div className="glass-panel p-5 rounded-2xl border-white/5 bg-dark-900/20 flex flex-col gap-4 min-h-[550px]">
                    
                    <div className="flex justify-between items-center border-b border-white/5 pb-3">
                      <div className="flex items-center gap-2">
                        <span className="w-5 h-5 rounded-lg bg-teal-500/10 text-teal-400 border border-teal-500/20 flex items-center justify-center font-sans text-xs font-bold">2</span>
                        <h4 className="text-sm font-display font-extrabold text-slate-200">Standard Service Library Reference</h4>
                      </div>
                      
                      <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-slate-900 border border-white/5 text-slate-400">
                        Library Total: <strong className="text-teal-400">{masterTableRows.length}</strong>
                      </span>
                    </div>

                    {/* Search & Customisation reference controls */}
                    <div className="flex flex-col sm:flex-row gap-3 items-center">
                      <div className="relative flex-grow w-full">
                        <span className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
                          <Icon name="search" className="w-4 h-4" />
                        </span>
                        <input
                          type="text"
                          placeholder="Search standard services database..."
                          value={masterSearchTerm}
                          onChange={(e) => setMasterSearchTerm(e.target.value)}
                          className="glass-input text-xs pl-10 pr-4 py-2 rounded-xl w-full bg-dark-950 border-white/10"
                        />
                      </div>
                      <button
                        onClick={() => {
                          setMasterTableRows(STANDARD_SERVICES_SLA_DATA);
                          showAlert('info', 'Standard reference table reset to baseline values.');
                        }}
                        className="px-3.5 py-2 rounded-xl border border-slate-800 hover:border-slate-700 text-slate-400 hover:text-slate-200 bg-dark-950 text-xs font-semibold flex items-center gap-1.5 transition-all shadow"
                        title="Reset customized reference to standard text values"
                      >
                        <Icon name="rotate-ccw" className="w-3.5 h-3.5" />
                        Reset Standards
                      </button>
                    </div>

                    <p className="text-[10px] text-slate-400 font-sans leading-relaxed border-b border-white/[0.03] pb-2.5">
                      ⚠️ <strong>Inline Customisation Mode:</strong> You can edit any standard reference cell below. Changes instantly apply to name standardisation and SLA sync calculations on the left!
                    </p>

                    {/* Master Reference Grid */}
                    <div className="overflow-x-auto border border-white/5 rounded-xl bg-dark-950/20 min-h-[300px] max-h-[460px]">
                      <table className="w-full text-left text-xs border-collapse">
                        <thead>
                          <tr className="border-b border-white/5 text-slate-500 font-bold uppercase tracking-wider font-sans bg-dark-950/80 sticky top-0 z-10">
                            <th className="py-2.5 px-3 w-10 text-center">SNo</th>
                            <th className="py-2.5 px-3">Standard Service Name</th>
                            <th className="py-2.5 px-3 w-24">Type</th>
                            <th className="py-2.5 px-3 w-28">Department</th>
                            <th className="py-2.5 px-3 w-20 text-center">SLA (TAT)</th>
                            <th className="py-2.5 px-3 w-24 text-center">{selectedProperty} SLA</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-white/[0.02]">
                          {activeStandardServices.filter(row => {
                            const term = masterSearchTerm.trim().toLowerCase();
                            if (!term) return true;
                            return (
                              row.service.toLowerCase().includes(term) ||
                              row.department.toLowerCase().includes(term) ||
                              row.type.toLowerCase().includes(term)
                            );
                          }).slice(0, 100).map((row, idx) => {
                            const meta = getServiceMetadata(row.service);
                            return (
                              <tr key={idx} className="hover:bg-white/[0.01] transition-colors group text-slate-300">
                                
                                {/* S No */}
                                <td className="py-2 px-1 font-mono text-center text-slate-500 select-none">
                                  {idx + 1}
                                </td>

                                {/* Service Name standard edit */}
                                <td className="py-1 px-1">
                                  <input
                                    type="text"
                                    value={row.service}
                                    onChange={(e) => {
                                      const val = e.target.value;
                                      setMasterTableRows(prev => prev.map(r => r.service === row.service ? { ...r, service: val } : r));
                                    }}
                                    className="bg-transparent border-none w-full text-xs py-1.5 px-2 rounded focus:bg-dark-900/80 focus:ring-1 focus:ring-brand-500 transition-all font-mono text-teal-300 font-semibold"
                                  />
                                </td>

                                {/* Type standard edit */}
                                <td className="py-1 px-1">
                                  <select
                                    value={row.type}
                                    onChange={(e) => {
                                      const val = e.target.value;
                                      setMasterTableRows(prev => prev.map(r => r.service === row.service ? { ...r, type: val } : r));
                                    }}
                                    className="bg-transparent border-none w-full text-xs py-1.5 px-1.5 rounded focus:bg-dark-900/80 focus:ring-1 focus:ring-brand-500 text-slate-300 transition-all cursor-pointer select-dropdown-custom font-semibold"
                                  >
                                    <option value="COMPLAINT">COMPLAINT</option>
                                    <option value="REQUEST">REQUEST</option>
                                    <option value="COMMUNICATION">COMMUNICATION</option>
                                    <option value="UTILITY">UTILITY</option>
                                  </select>
                                </td>

                                {/* Department standard edit */}
                                <td className="py-1 px-1">
                                  <select
                                    value={row.department}
                                    onChange={(e) => {
                                      const val = e.target.value;
                                      setMasterTableRows(prev => prev.map(r => r.service === row.service ? { ...r, department: val } : r));
                                    }}
                                    className="bg-transparent border-none w-full text-xs py-1.5 px-1.5 rounded focus:bg-dark-900/80 focus:ring-1 focus:ring-brand-500 text-slate-300 transition-all cursor-pointer select-dropdown-custom font-semibold"
                                  >
                                    <option value="ENGINEERING">ENGINEERING</option>
                                    <option value="HOUSEKEEPING">HOUSEKEEPING</option>
                                    <option value="FRONT OFFICE">FRONT OFFICE</option>
                                    <option value="FOOD & BEVERAGE">FOOD & BEVERAGE</option>
                                    <option value="SECURITY">SECURITY</option>
                                    <option value="IT">IT</option>
                                  </select>
                                </td>

                                {/* SLA (TAT) standard edit */}
                                <td className="py-1 px-1">
                                  <input
                                    type="text"
                                    value={row.sla}
                                    placeholder={meta.originalPropSla || "N/A"}
                                    onChange={(e) => {
                                      const val = e.target.value;
                                      setMasterTableRows(prev => prev.map(r => r.service === row.service ? { ...r, sla: val } : r));
                                    }}
                                    className={`bg-transparent border-none w-full text-xs py-1.5 px-2 rounded focus:bg-dark-900/80 focus:ring-1 focus:ring-brand-500 text-center font-mono transition-all font-semibold ${
                                      (!row.sla || row.sla.toString().trim() === "0" || row.sla.toString().trim() === "")
                                        ? 'text-emerald-400 bg-emerald-950/20 border-l border-emerald-500'
                                        : 'text-slate-300'
                                    }`}
                                    title={(!row.sla || row.sla.toString().trim() === "0" || row.sla.toString().trim() === "") ? `Autofilled from property SLA: ${meta.sla}` : ""}
                                  />
                                </td>

                                {/* Property SLA standard edit */}
                                <td className="py-1 px-1">
                                  <input
                                    type="text"
                                    value={row.properties ? (row.properties[selectedProperty] || "") : ""}
                                    placeholder={meta.originalSla || "N/A"}
                                    onChange={(e) => {
                                      const val = e.target.value;
                                      setMasterTableRows(prev => prev.map(r => {
                                        if (r.service === row.service) {
                                          const updatedProps = { ...r.properties, [selectedProperty]: val };
                                          return { ...r, properties: updatedProps };
                                        }
                                        return r;
                                      }));
                                    }}
                                    className={`bg-transparent border-none w-full text-xs py-1.5 px-2 rounded focus:bg-dark-900/80 focus:ring-1 focus:ring-brand-500 text-center font-mono transition-all font-semibold ${
                                      (!row.properties || !row.properties[selectedProperty] || row.properties[selectedProperty].toString().trim() === "")
                                        ? 'text-emerald-400 bg-emerald-950/20 border-l border-emerald-500'
                                        : 'text-slate-300'
                                    }`}
                                    title={(!row.properties || !row.properties[selectedProperty] || row.properties[selectedProperty].toString().trim() === "") ? `Autofilled from base SLA (TAT): ${meta.sla}` : ""}
                                  />
                                </td>

                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                      {activeStandardServices.filter(row => {
                        const term = masterSearchTerm.trim().toLowerCase();
                        if (!term) return true;
                        return (
                          row.service.toLowerCase().includes(term) ||
                          row.department.toLowerCase().includes(term) ||
                          row.type.toLowerCase().includes(term)
                        );
                      }).length > 100 && (
                        <div className="p-3 text-center text-slate-500 text-[10px] italic border-t border-white/5 font-sans">
                          Showing first 100 search results for rendering speed. Use search query to find specific services.
                        </div>
                      )}
                    </div>
                  </div>

                </div>

              </div>
            )}

          </main>

          {/* Footer */}
          <footer className="glass-panel border-t border-white/5 py-4 px-8 text-center text-xs text-slate-500 flex flex-col md:flex-row items-center justify-between gap-4 mt-auto">
            <div>
              <span>HotelOps Master Service Standardizer &copy; 2026. All rights reserved.</span>
            </div>
            <div className="flex space-x-4">
              <span className="hover:text-slate-400 transition-colors">v4.0.0 (Autonomic 4-Box Layout)</span>
              <span className="text-slate-700">|</span>
              <span className="hover:text-slate-400 transition-colors">Active Database Services Audit Tool</span>
            </div>
          </footer>

          {/* Full Screen Maximized Modal Overlay */}
          {maximizedBox !== null && (
            <div className="fixed inset-0 z-50 bg-dark-950/98 backdrop-blur-xl p-6 md:p-12 flex flex-col gap-6 animate-slide-up">
              
              {/* Modal Header */}
              <div className="flex justify-between items-center border-b border-white/10 pb-4">
                <div className="flex items-center space-x-3">
                  <div className={`p-2.5 rounded-xl text-white ${
                    maximizedBox === 'box1' ? 'bg-teal-500' :
                    maximizedBox === 'box2' ? 'bg-blue-500' :
                    maximizedBox === 'box3' ? 'bg-emerald-500' :
                    maximizedBox === 'box4' ? 'bg-rose-500' :
                    maximizedBox === 'box6' ? 'bg-amber-500' :
                    maximizedBox === 'box7' ? 'bg-indigo-600' :
                    'bg-teal-600'
                  }`}>
                    <Icon name={
                      maximizedBox === 'box1' ? 'file-json' :
                      maximizedBox === 'box2' ? 'copy' :
                      maximizedBox === 'box3' ? 'check-square' :
                      maximizedBox === 'box4' ? 'alert-triangle' :
                      maximizedBox === 'box6' ? 'alert-octagon' :
                      maximizedBox === 'box7' ? 'sliders' :
                      'database'
                    } className="w-6 h-6" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-display font-extrabold text-white">
                      {maximizedBox === 'box1' && "Box 1: JSON Database Services Input"}
                      {maximizedBox === 'box2' && "Box 2: Standardized JSON Output"}
                      {maximizedBox === 'box3' && "Box 3: Already Existing Services"}
                      {maximizedBox === 'box4' && "Box 4: Services to be Added (New)"}
                      {maximizedBox === 'box5' && "Box 5: Combined Database Audit List"}
                      {maximizedBox === 'box6' && "Box 6: Similar Services / Potential Duplicates"}
                      {maximizedBox === 'box7' && "Box 7: Property Master SLA Ledger"}
                    </h2>
                    <p className="text-xs text-slate-400 mt-0.5">Full screen interactive analysis mode</p>
                  </div>
                </div>

                <button 
                  onClick={() => setMaximizedBox(null)}
                  className="bg-dark-800 hover:bg-dark-700 text-slate-300 p-2.5 rounded-xl border border-slate-700 hover:border-slate-600 transition-all flex items-center gap-1.5 text-xs font-semibold"
                >
                  <Icon name="x" className="w-4 h-4" /> Close Full Screen
                </button>
              </div>

              {/* Modal Content */}
              <div className="flex-grow flex flex-col min-h-0 bg-dark-900/40 p-6 border border-white/5 rounded-2xl relative overflow-y-auto">
                {/* BOX 1 Maximized */}
                {maximizedBox === 'box1' && (
                  <div className="flex flex-col gap-4 h-full">
                    <div className="flex justify-between items-center text-xs">
                      <span className="text-slate-400">Pasted database JSON input space. Double check formatting below.</span>
                      <span className="text-teal-400 bg-teal-950/40 border border-teal-800/30 px-3 py-1 rounded font-mono">
                        Services Count: <strong>{jsonCount}</strong>
                      </span>
                    </div>
                    <textarea 
                      value={jsonRawText}
                      onChange={handleJsonTextareaChange}
                      className="glass-input font-mono text-xs p-4 rounded-xl flex-grow resize-none w-full h-full bg-dark-950 border-white/10"
                      placeholder="Paste database JSON here..."
                    />
                  </div>
                )}

                {/* BOX 2 Maximized */}
                {maximizedBox === 'box2' && (
                  <div className="flex flex-col gap-4 h-full">
                    <div className="flex justify-between items-center text-xs">
                      <span className="text-slate-400">Standardized output query array or objects.</span>
                      <div className="flex gap-2">
                        <button 
                          onClick={copyConvertedJsonToClipboard}
                          className="bg-dark-800 hover:bg-dark-700 text-slate-300 px-3 py-1.5 rounded border border-slate-800 text-xs font-semibold flex items-center gap-1"
                        >
                          <Icon name="copy" className="w-3.5 h-3.5" /> Copy Output
                        </button>
                        <button 
                          onClick={downloadConvertedJson}
                          className="bg-teal-600 hover:bg-teal-500 text-white px-3 py-1.5 rounded border border-teal-500/50 text-xs font-semibold flex items-center gap-1"
                        >
                          <Icon name="download" className="w-3.5 h-3.5" /> Download JSON
                        </button>
                      </div>
                    </div>
                    <div className="flex-grow bg-dark-950/80 p-6 border border-white/10 rounded-xl overflow-y-auto font-mono text-xs text-emerald-300">
                      {matchResults ? (
                        <pre className="whitespace-pre-wrap select-all font-medium">
                          {(() => {
                            const convertedData = matchResults.map(res => {
                              if (typeof res.originalItem === 'string') {
                                return res.standardizedName;
                              } else if (res.originalItem && typeof res.originalItem === 'object') {
                                const newItem = { ...res.originalItem };
                                newItem.service = res.standardizedName;
                                return newItem;
                              } else {
                                return { service: res.standardizedName };
                              }
                            });
                            const isOriginalNdjson = !jsonRawText.trim().startsWith('[');
                            return isOriginalNdjson 
                              ? convertedData.map(item => JSON.stringify(item)).join('\\n')
                              : JSON.stringify(convertedData, null, 2);
                          })()}
                        </pre>
                      ) : (
                        <div className="flex items-center justify-center h-full text-slate-500 italic">No matches evaluated yet. Run Standardization first.</div>
                      )}
                    </div>
                  </div>
                )}

                {/* BOX 3 Maximized */}
                {maximizedBox === 'box3' && (
                  <div className="flex flex-col gap-4 h-full">
                    <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/5 pb-4">
                      <div className="flex items-center gap-4">
                        <span className="text-xs text-slate-400">Verify and check-off already existing standardized database entries.</span>
                        <div className="flex gap-2 items-center">
                          <button onClick={selectAllExisting} className="px-2.5 py-1 rounded bg-teal-950/40 hover:bg-teal-950/60 border border-teal-800/30 text-teal-400 text-[10px] font-bold">Select All</button>
                          <button onClick={deselectAllExisting} className="px-2.5 py-1 rounded bg-rose-950/40 hover:bg-rose-950/60 border border-rose-800/30 text-rose-400 text-[10px] font-bold">Deselect All</button>
                          <span className="text-slate-700">|</span>
                          <button onClick={syncExistingToSlaTable} className="px-2.5 py-1 rounded bg-emerald-950/40 hover:bg-emerald-950/60 border border-emerald-800/30 text-emerald-400 text-[10px] font-bold flex items-center gap-1">
                            🔄 Sync to SLA Table ({selectedExisting.size})
                          </button>
                        </div>
                      </div>
                      <div className="relative w-full md:w-80">
                        <span className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
                          <Icon name="search" className="w-4 h-4" />
                        </span>
                        <input 
                          type="text" 
                          placeholder="Search existing services list..." 
                          value={existingSearchTerm}
                          onChange={(e) => setExistingSearchTerm(e.target.value)}
                          className="glass-input text-xs pl-10 pr-4 py-2 rounded-xl w-full bg-dark-950 border-white/10"
                        />
                      </div>
                    </div>

                    <div className="flex-grow overflow-y-auto">
                      {matchResults ? (
                        filteredExistingServices.length > 0 ? (
                          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                            {filteredExistingServices.map((res, idx) => (
                              <div key={idx} className="p-4 rounded-xl bg-dark-900/60 border border-white/5 flex gap-3 items-start hover:border-white/10 transition-all">
                                <input 
                                  type="checkbox"
                                  checked={selectedExisting.has(res.standardizedName)}
                                  onChange={() => toggleExisting(res.standardizedName)}
                                  className="w-4 h-4 mt-0.5 rounded border-slate-700 bg-slate-900 text-teal-500 focus:ring-teal-500 focus:ring-offset-dark-950 cursor-pointer accent-teal-500"
                                />
                                <div className="flex-grow flex flex-col gap-1.5 min-w-0">
                                  <div className="flex items-center justify-between font-semibold font-sans">
                                    <span className="text-slate-200 truncate pr-2 text-xs" title={res.originalName}>{res.originalName}</span>
                                    <span className="text-emerald-400 font-mono text-[10px] font-bold px-1.5 py-0.5 rounded bg-emerald-950/30 border border-emerald-800/20 flex-shrink-0">
                                      {res.matchScore === 1.0 ? "Exact" : res.matchScore}
                                    </span>
                                  </div>
                                  <div className="text-[10px] text-slate-500 flex items-center gap-1 font-sans">
                                    <Icon name="check-square" className="w-3 h-3 text-teal-400 flex-shrink-0" />
                                    <span className="text-slate-400 font-bold">Standard:</span>
                                    <span className="text-teal-300 font-mono truncate">{res.standardizedName}</span>
                                  </div>
                                  {(() => {
                                    const meta = getServiceMetadata(res.standardizedName);
                                    return (
                                      <div className="flex flex-wrap gap-1.5 mt-1.5 pb-0.5 font-sans">
                                        <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-teal-400 font-bold uppercase">
                                          Type: {meta.type}
                                        </span>
                                        <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-emerald-400 font-bold">
                                          SLA: {meta.sla} Min
                                        </span>
                                        <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-blue-400 font-semibold truncate max-w-[150px]" title={meta.department}>
                                          Dept: {meta.department}
                                        </span>
                                      </div>
                                    );
                                  })()}
                                  {res.isDuplicate && (
                                    <div className="text-[9px] text-orange-400 font-semibold flex items-center gap-1">
                                      <Icon name="alert-triangle" className="w-2.5 h-2.5" />
                                      Duplicate standard target map detected
                                    </div>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <div className="flex items-center justify-center h-full text-slate-500 italic">No matching existing services.</div>
                        )
                      ) : (
                        <div className="flex items-center justify-center h-full text-slate-500 italic">No matches evaluated. Run Standardization first.</div>
                      )}
                    </div>
                  </div>
                )}

                {/* BOX 4 Maximized */}
                {maximizedBox === 'box4' && (
                  <div className="flex flex-col gap-4 h-full">
                    <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/5 pb-4">
                      <div className="flex items-center gap-4">
                        <span className="text-xs text-slate-400">Audit and check-off the missing system standard services you want to create.</span>
                        <div className="flex gap-2 items-center">
                          <button onClick={selectAllNew} className="px-2.5 py-1 rounded bg-rose-950/40 hover:bg-rose-950/60 border border-rose-800/30 text-rose-400 text-[10px] font-bold">Select All</button>
                          <button onClick={deselectAllNew} className="px-2.5 py-1 rounded bg-slate-900 hover:bg-white/5 border border-white/5 text-slate-400 text-[10px] font-bold">Deselect All</button>
                          <span className="text-slate-700">|</span>
                          <button onClick={syncNewToSlaTable} className="px-2.5 py-1 rounded bg-emerald-950/40 hover:bg-emerald-950/60 border border-emerald-800/30 text-emerald-400 text-[10px] font-bold flex items-center gap-1">
                            🔄 Sync to SLA Table ({selectedNew.size})
                          </button>
                        </div>
                      </div>
                      <div className="relative w-full md:w-80">
                        <span className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
                          <Icon name="search" className="w-4 h-4" />
                        </span>
                        <input 
                          type="text" 
                          placeholder="Search missing services to add..." 
                          value={newSearchTerm}
                          onChange={(e) => setNewSearchTerm(e.target.value)}
                          className="glass-input text-xs pl-10 pr-4 py-2 rounded-xl w-full bg-dark-950 border-white/10"
                        />
                      </div>
                    </div>

                    <div className="flex-grow overflow-y-auto">
                      {matchResults ? (
                        filteredNewServices.length > 0 ? (
                          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                            {filteredNewServices.map((stdName, idx) => (
                              <div key={idx} className="p-4 rounded-xl bg-rose-950/5 border border-rose-900/10 flex gap-3 items-start hover:border-rose-900/20 transition-all">
                                <input 
                                  type="checkbox"
                                  checked={selectedNew.has(stdName)}
                                  onChange={() => toggleNew(stdName)}
                                  className="w-4 h-4 mt-0.5 rounded border-slate-700 bg-slate-900 text-rose-500 focus:ring-rose-500 focus:ring-offset-dark-950 cursor-pointer accent-rose-500"
                                />
                                <div className="flex-grow flex flex-col gap-1 min-w-0 text-xs font-sans">
                                  <div className="flex items-center justify-between font-semibold">
                                    <span className="text-rose-300 font-bold truncate pr-2" title={stdName}>{stdName}</span>
                                    {manuallyApprovedNew.has(stdName.toLowerCase()) ? (
                                      <span className="text-emerald-400 font-mono text-[9px] font-bold px-1.5 py-0.5 rounded bg-emerald-950/40 border border-emerald-800/20 uppercase flex-shrink-0 flex items-center gap-1">
                                        Approved
                                        <button 
                                          onClick={(e) => { e.stopPropagation(); disapproveNewService(stdName); }}
                                          className="text-rose-400 hover:text-rose-300 font-bold ml-1 font-sans cursor-pointer focus:outline-none"
                                          title="Move back to Potential Duplicates"
                                        >
                                          ✕
                                        </button>
                                      </span>
                                    ) : (
                                      <span className="text-rose-400 font-mono text-[9px] font-bold px-1.5 py-0.5 rounded bg-rose-950/40 border border-rose-800/20 uppercase flex-shrink-0">
                                        Missing
                                      </span>
                                    )}
                                  </div>
                                  <div className="text-[10px] text-slate-500 flex items-center justify-between mt-1">
                                    <div>Status: <strong className="text-slate-300">Standard Service</strong></div>
                                    <div className="text-rose-400/80 font-bold">Needs Creation</div>
                                  </div>
                                  {(() => {
                                    const meta = getServiceMetadata(stdName);
                                    return (
                                      <div className="flex flex-wrap gap-1.5 mt-1.5 pb-0.5 font-sans">
                                        <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-teal-400 font-bold uppercase">
                                          Type: {meta.type}
                                        </span>
                                        <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-emerald-400 font-bold">
                                          SLA: {meta.sla} Min
                                        </span>
                                        <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-blue-400 font-semibold truncate max-w-[150px]" title={meta.department}>
                                          Dept: {meta.department}
                                        </span>
                                      </div>
                                    );
                                  })()}
                                </div>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <div className="flex items-center justify-center h-full text-slate-500 italic">No matching missing services.</div>
                        )
                      ) : (
                        <div className="flex items-center justify-center h-full text-slate-500 italic">No matches evaluated. Run Standardization first.</div>
                      )}
                    </div>
                  </div>
                )}

                {/* BOX 5 Maximized */}
                {maximizedBox === 'box5' && (
                  <div className="flex flex-col gap-4 h-full">
                    <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/5 pb-4">
                      <div>
                        <span className="text-xs text-slate-400 font-sans">
                          Complete array of services in the database after standardized renames are executed and checked new ones are created.
                        </span>
                        <div className="text-[11px] text-teal-400 font-bold mt-1 font-sans">
                          Total Active Services: {combinedServicesList.length} ({selectedExisting.size} existing + {selectedNew.size} added new)
                        </div>
                      </div>
                      <button 
                        onClick={() => {
                          navigator.clipboard.writeText(JSON.stringify(combinedServicesList, null, 2));
                          showAlert('success', 'Combined services array copied!');
                        }}
                        className="bg-teal-600 hover:bg-teal-500 text-white px-4 py-2 rounded-xl text-xs font-semibold flex items-center gap-1.5 shadow-md shadow-teal-600/10 font-sans"
                      >
                        <Icon name="copy" className="w-4 h-4" /> Copy Complete Array List
                      </button>
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 flex-grow min-h-0">
                      
                      {/* Left: Code Output */}
                      <div className="lg:col-span-1 bg-dark-950 p-4 border border-white/5 rounded-xl overflow-y-auto flex flex-col">
                        <span className="text-[10px] uppercase tracking-wider font-bold text-slate-500 mb-2 font-sans">Array Representation</span>
                        <pre className="font-mono text-xs text-emerald-400 whitespace-pre-wrap select-all flex-grow min-h-0">
                          {JSON.stringify(combinedServicesList, null, 2)}
                        </pre>
                      </div>

                      {/* Right: Grid of Items */}
                      <div className="lg:col-span-2 bg-dark-950/40 p-4 border border-white/5 rounded-xl overflow-y-auto flex flex-col">
                        <span className="text-[10px] uppercase tracking-wider font-bold text-slate-500 mb-2 font-sans">Audited Services List</span>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 overflow-y-auto pr-2">
                          {combinedServicesList.map((service, idx) => {
                            const isExisting = selectedExisting.has(service);
                            return (
                              <div key={idx} className={`p-2.5 rounded-lg border text-xs flex items-center justify-between font-sans ${
                                isExisting 
                                  ? 'bg-emerald-950/10 border-emerald-500/10 text-emerald-300' 
                                  : 'bg-rose-950/10 border-rose-500/10 text-rose-300'
                              }`}>
                                <div className="flex items-center gap-2 min-w-0">
                                  <span className="text-[10px] text-slate-500 font-mono w-6">{idx + 1}.</span>
                                  <span className="font-semibold truncate">{service}</span>
                                </div>
                                <span className={`px-2 py-0.5 rounded text-[8px] font-mono uppercase font-bold flex-shrink-0 ${
                                  isExisting ? 'bg-emerald-950/40 border border-emerald-800/30 text-emerald-400' : 'bg-rose-950/40 border border-rose-800/30 text-rose-400'
                                }`}>
                                  {isExisting ? 'Existing' : 'Added New'}
                                </span>
                              </div>
                            );
                          })}
                        </div>
                      </div>

                    </div>
                  </div>
                )}

                {/* BOX 6 Maximized */}
                {maximizedBox === 'box6' && (
                  <div className="flex flex-col gap-4 h-full">
                    <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/5 pb-4">
                      <div>
                        <span className="text-xs text-slate-400 font-sans">
                          Potential duplicate services that are similar to existing services in your database (differing by 1-2 words).
                        </span>
                        <div className="text-[11px] text-amber-400 font-bold mt-1 font-sans">
                          Similar Services Excluded: {similarDuplicateServices.length}
                        </div>
                      </div>
                      <div className="flex gap-2">
                        <button onClick={selectAllSimilar} className="bg-amber-600/20 hover:bg-amber-600/30 text-amber-300 border border-amber-500/20 px-3 py-1.5 rounded-lg text-xs font-semibold">Check All</button>
                        <button onClick={deselectAllSimilar} className="bg-dark-800 hover:bg-dark-700 text-slate-300 border border-slate-700 px-3 py-1.5 rounded-lg text-xs font-semibold font-sans">Uncheck All</button>
                      </div>
                    </div>

                    <div className="flex-grow overflow-y-auto border border-white/5 rounded-xl bg-dark-950/40 p-4">
                      {filteredSimilarServices.length > 0 ? (
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                          {filteredSimilarServices.map((dup, idx) => {
                            const meta = getServiceMetadata(dup.standardName);
                            return (
                              <div key={idx} className="p-3.5 rounded-xl bg-amber-950/10 border border-amber-900/10 flex gap-3 items-start text-xs hover:border-amber-900/20 transition-all font-sans">
                                <input 
                                  type="checkbox"
                                  checked={selectedNew.has(dup.standardName)}
                                  onChange={() => toggleNew(dup.standardName)}
                                  className="w-4 h-4 mt-0.5 rounded border-slate-700 bg-slate-900 text-amber-500 focus:ring-amber-500 focus:ring-offset-dark-950 cursor-pointer accent-amber-500 flex-shrink-0"
                                />
                                <div className="flex-grow flex flex-col gap-1 min-w-0">
                                  <div className="flex items-center justify-between font-semibold">
                                    <span className="text-amber-300 font-bold truncate pr-2 text-sm">{dup.standardName}</span>
                                    <span className="text-amber-400 font-mono text-[9px] font-bold px-1.5 py-0.5 rounded bg-amber-950/40 border border-amber-800/20 uppercase flex-shrink-0">
                                      Similar
                                    </span>
                                  </div>
                                  <div className="text-[10px] text-slate-400 mt-1.5">
                                    <span className="text-slate-500 font-semibold">Similar to existing:</span> <strong className="text-slate-300">{dup.similarTo.map(s => s.existingName).join(', ')}</strong>
                                  </div>
                                  <div className="text-[10px] text-amber-400/80 italic mt-0.5">
                                    Reason: {dup.similarTo.map(s => s.reason).join(' | ')}
                                  </div>
                                  <div className="flex flex-wrap items-center gap-1.5 mt-2 pt-1 border-t border-white/5 w-full font-sans">
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-teal-400 font-bold uppercase">
                                      Type: {meta.type}
                                    </span>
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-emerald-400 font-bold">
                                      SLA: {meta.sla} Min
                                    </span>
                                    <span className="px-1.5 py-0.5 rounded bg-dark-950 border border-white/5 text-[8px] font-mono text-blue-400 font-semibold truncate max-w-[100px]" title={meta.department}>
                                      Dept: {meta.department}
                                    </span>
                                    <button 
                                      onClick={() => approveNewService(dup.standardName)}
                                      className="px-2.5 py-0.5 rounded bg-emerald-950/40 hover:bg-emerald-900/50 border border-emerald-500/30 text-[9px] font-bold text-emerald-400 flex items-center gap-1 transition-all ml-auto cursor-pointer focus:outline-none"
                                      title="Mark as distinct service and move to new services box"
                                    >
                                      🔓 Move to New
                                    </button>
                                  </div>
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      ) : (
                        <div className="flex items-center justify-center text-center p-12 text-slate-500 text-sm italic h-full">
                          No similar services found matching the filters.
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {/* BOX 7 Maximized */}
                {maximizedBox === 'box7' && (
                  <div className="flex flex-col gap-4 h-full">
                    <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/5 pb-4">
                      <div>
                        <span className="text-xs text-slate-400 font-sans">
                          A complete standardized view of all 496 services for the selected property <strong className="text-teal-400">{selectedProperty}</strong>.
                        </span>
                        <div className="text-[11px] text-teal-400 font-bold mt-1 font-sans">
                          Total Services: {filteredLedgerServices.length} / 496
                        </div>
                      </div>
                      
                      {/* Search & Export Buttons */}
                      <div className="flex flex-wrap items-center gap-3">
                        <div className="relative">
                          <span className="absolute inset-y-0 left-0 flex items-center pl-2.5 pointer-events-none text-slate-500">
                            <Icon name="search" className="w-3.5 h-3.5" />
                          </span>
                          <input 
                            type="text" 
                            placeholder="Search ledger..." 
                            value={ledgerSearchTerm}
                            onChange={(e) => setLedgerSearchTerm(e.target.value)}
                            className="glass-input pl-8 pr-3 py-1.5 rounded-lg text-xs w-60 bg-dark-900/60 border-white/5 focus:ring-1 focus:ring-brand-500 text-slate-200"
                          />
                          {ledgerSearchTerm && (
                            <button 
                              onClick={() => setLedgerSearchTerm("")} 
                              className="absolute inset-y-0 right-0 flex items-center pr-2.5 text-slate-400 hover:text-white focus:outline-none"
                            >
                              ×
                            </button>
                          )}
                        </div>
                      </div>
                    </div>

                    <div className="flex-grow overflow-y-auto border border-white/5 rounded-xl bg-dark-950/40">
                      <table className="w-full text-left text-xs border-collapse">
                        <thead>
                          <tr className="border-b border-white/10 text-slate-400 font-bold uppercase tracking-wider font-sans bg-dark-950 sticky top-0 z-10">
                            <th className="py-3.5 px-4 w-14 text-center">SNo</th>
                            <th className="py-3.5 px-4 text-left">Standard Service Name</th>
                            <th className="py-3.5 px-4 w-28 text-center">Type</th>
                            <th className="py-3.5 px-4 w-36 text-left">Department</th>
                            <th className="py-3.5 px-4 w-28 text-center">{selectedProperty} SLA</th>
                            <th className="py-3.5 px-4 w-36 text-center">DB Status</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-white/[0.04] text-slate-300 font-sans">
                          {filteredLedgerServices.length > 0 ? (
                            filteredLedgerServices.map((item, idx) => (
                              <tr key={idx} className="hover:bg-white/[0.02] transition-colors">
                                <td className="py-3 px-4 font-mono text-center text-slate-500 select-none">{idx + 1}</td>
                                <td className="py-3 px-4 font-mono font-semibold text-teal-300 text-sm">{item.service}</td>
                                <td className="py-3 px-4 text-center">
                                  <span className={`px-2 py-1 rounded text-[10px] font-bold ${
                                    item.type === 'COMPLAINT' ? 'bg-rose-950/40 text-rose-400 border border-rose-900/30' :
                                    item.type === 'REQUEST' ? 'bg-blue-950/40 text-blue-400 border border-blue-900/30' :
                                    'bg-slate-800/50 text-slate-400 border border-slate-700/30'
                                  }`}>
                                    {item.type}
                                  </span>
                                </td>
                                <td className="py-3 px-4 text-slate-400 font-semibold">{item.department}</td>
                                <td className="py-3 px-4 text-center font-mono font-bold text-base text-emerald-400 bg-emerald-950/10 border-r border-emerald-900/10">
                                  {item.sla} Min
                                </td>
                                <td className="py-3 px-4 text-center">
                                  {item.isExisting ? (
                                    <span className="px-2.5 py-1 rounded text-[10px] font-semibold bg-teal-950/40 border border-teal-800/30 text-teal-400">
                                      Matched Existing
                                    </span>
                                  ) : (
                                    <span className="px-2.5 py-1 rounded text-[10px] font-semibold bg-rose-950/30 border border-rose-900/20 text-rose-400/80">
                                      Needs Creation (New)
                                    </span>
                                  )}
                                </td>
                              </tr>
                            ))
                          ) : (
                            <tr>
                              <td colSpan="6" className="py-24 text-center text-slate-500 text-sm italic">
                                No services found matching your search query.
                              </td>
                            </tr>
                          )}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

        </div>
      );
    };

    const root = ReactDOM.createRoot(document.getElementById('root'));
    root.render(<App />);
  </script>
</body>
</html>
"""

    # Do the simple replacement
    output_html = html_template.replace("__SERVICES_PLACEHOLDER__", services_js_array) \
                               .replace("__SERVICES_SLA_PLACEHOLDER__", services_sla_js_array) \
                               .replace("__PROPERTY_NAMES_PLACEHOLDER__", property_names_js) \
                               .replace("__PROPERTY_CSV_DATA_PLACEHOLDER__", property_csv_data_js)

    with open('index.html', 'w', encoding='utf-8') as out_f:
        out_f.write(output_html)
        
    print("SUCCESS: index.html has been generated successfully and written to c:/Users/abish/OneDrive/Desktop/Antigravity/SLA CM/index.html")

if __name__ == '__main__':
    main()
