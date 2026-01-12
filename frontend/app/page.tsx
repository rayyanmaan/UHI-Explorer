'use client';

import { useState, useEffect, useRef } from 'react';
import { Search, Map, BarChart3, Shield, ArrowRight } from 'lucide-react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';

export default function Home() {
  const router = useRouter();
  const [searchQuery, setSearchQuery] = useState('');
  const [suggestions, setSuggestions] = useState<any[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const suggestionRef = useRef<HTMLDivElement>(null);

  const popularCities = [
    { name: "Tokyo", country: "Japan" },
    { name: "New York", country: "USA" },
    { name: "Mumbai", country: "India" },
    { name: "London", country: "UK" }
  ];

  // Robust fallback for city suggestions
  const cityDatabase = [
    "Mumbai, India", "Delhi, India", "Bangalore, India", "Hyderabad, India", "Ahmedabad, India", "Chennai, India", "Kolkata, India",
    "New York, USA", "Los Angeles, USA", "Chicago, USA", "Houston, USA", "Phoenix, USA", "Philadelphia, USA", "San Antonio, USA",
    "London, UK", "Manchester, UK", "Birmingham, UK", "Glasgow, UK", "Liverpool, UK", "Leeds, UK",
    "Tokyo, Japan", "Osaka, Japan", "Kyoto, Japan", "Nagoya, Japan", "Sapporo, Japan", "Fukuoka, Japan",
    "Paris, France", "Marseille, France", "Lyon, France", "Toulouse, France", "Nice, France",
    "Berlin, Germany", "Munich, Germany", "Hamburg, Germany", "Frankfurt, Germany", "Cologne, Germany",
    "Sydney, Australia", "Melbourne, Australia", "Brisbane, Australia", "Perth, Australia", "Adelaide, Australia",
    "Toronto, Canada", "Montreal, Canada", "Vancouver, Canada", "Ottawa, Canada", "Calgary, Canada",
    "Dubai, UAE", "Abu Dhabi, UAE", "Singapore, Singapore", "Hong Kong, China", "Seoul, South Korea"
  ];

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (suggestionRef.current && !suggestionRef.current.contains(event.target as Node)) {
        setShowSuggestions(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  useEffect(() => {
    if (searchQuery.length > 1) {
      const fetchSuggestions = async () => {
        try {
          const res = await fetch(`http://localhost:8000/api/v1/cities/suggest?q=${encodeURIComponent(searchQuery)}`);
          if (res.ok) {
            const data = await res.json();
            if (data.suggestions && data.suggestions.length > 0) {
              setSuggestions(data.suggestions.map((s: any) => ({ label: s.label, value: s.value })));
            } else {
              // Fallback to manual list if API returns nothing
              const filtered = cityDatabase.filter(c => c.toLowerCase().includes(searchQuery.toLowerCase()));
              setSuggestions(filtered.map(c => ({ label: c, value: c.split(',')[0] })));
            }
          } else {
            // Fallback if API fails
            const filtered = cityDatabase.filter(c => c.toLowerCase().includes(searchQuery.toLowerCase()));
            setSuggestions(filtered.map(c => ({ label: c, value: c.split(',')[0] })));
          }
          setShowSuggestions(true);
        } catch (err) {
          // Final fallback
          const filtered = cityDatabase.filter(c => c.toLowerCase().includes(searchQuery.toLowerCase()));
          setSuggestions(filtered.map(c => ({ label: c, value: c.split(',')[0] })));
          setShowSuggestions(true);
        }
      };
      const debounce = setTimeout(fetchSuggestions, 200);
      return () => clearTimeout(debounce);
    } else {
      setSuggestions([]);
      setShowSuggestions(false);
    }
  }, [searchQuery]);

  const handleSearch = (e?: React.FormEvent) => {
    e?.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/dashboard?city=${encodeURIComponent(searchQuery)}`);
    }
  };

  const selectSuggestion = (city: string) => {
    setSearchQuery(city);
    setShowSuggestions(false);
    router.push(`/dashboard?city=${encodeURIComponent(city)}`);
  };

  return (
    <div className="min-h-screen flex flex-col items-center">
      {/* Refined Navigation - UHI EXPLORER Logo All-Caps Grey */}
      <nav className="w-full flex justify-between items-center py-10 px-10 max-w-[1600px]">
        <div className="flex items-center gap-3">
          <Link href="/" className="font-bold tracking-[0.2em] text-2xl text-white/40 hover:text-white transition-all uppercase">
            UHI EXPLORER
          </Link>
        </div>
        <div className="hidden md:flex gap-12 text-sm font-semibold uppercase tracking-[0.15em] text-white/50">
          <Link href="/dashboard" className="hover:text-white transition-standard">Dashboard</Link>
          <Link href="/about" className="hover:text-white transition-standard">Intelligence</Link>
          <Link href="/docs" className="hover:text-white transition-standard">Docs</Link>
        </div>
      </nav>

      {/* Hero Section */}
      <div className="centered-content flex-1 flex flex-col items-center justify-center text-center -mt-10 mb-20">
        <div className="inline-flex items-center gap-3 px-5 py-2.5 rounded-full bg-white/5 border border-white/10 text-[11px] font-bold uppercase tracking-[0.2em] text-white/50 mb-12">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-purple-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2 w-2 bg-purple-500"></span>
          </span>
          Live Satellite Consensus
        </div>

        {/* Hero Title - Removed full stop & unified bright white */}
        <h1 className="text-6xl md:text-8xl font-bold tracking-tight mb-12 max-w-5xl leading-[1.1] text-white animate-fade-in">
          Map Urban Heat Islands Globally
        </h1>

        <p className="text-xl text-white/40 mb-20 max-w-3xl font-regular leading-relaxed">
          The ultimate platform for high-resolution temporal analysis of city heat patterns, vegetation coverage, and industrial activity.
        </p>

        {/* Search Bar - Thinner, Narrower and Functional Dropdown */}
        <div className="w-full max-w-lg relative z-50 mb-10">
          <form onSubmit={handleSearch} className="group relative">
            <div className="absolute inset-0 bg-purple-600/5 blur-[50px] rounded-full opacity-0 group-hover:opacity-100 transition duration-1000" />
            <div className="relative glass rounded-[1.5rem] p-1 flex items-center h-14 ring-1 ring-white/10 focus-within:ring-purple-500/30 transition-all duration-300">
              <Search className="w-4 h-4 text-white/20 ml-5 shrink-0" />
              <input
                type="text"
                placeholder="Search city to initiate analysis..."
                className="bg-transparent border-none outline-none text-white px-4 py-1.5 w-full placeholder:text-white/20 text-base font-medium tracking-tight"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onFocus={() => searchQuery.length > 1 && setShowSuggestions(true)}
              />
              <button
                type="submit"
                className="bg-white text-black font-bold h-11 px-6 rounded-[1rem] hover:bg-neutral-200 transition-all flex items-center justify-center gap-2 shrink-0 mr-1 text-xs min-w-[90px]"
              >
                Analyze <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>

            {/* Suggestions Dropdown - "City, Country" */}
            {showSuggestions && suggestions.length > 0 && (
              <div
                ref={suggestionRef}
                className="absolute top-full left-0 right-0 mt-3 glass rounded-2xl overflow-hidden border border-white/10 shadow-[0_30px_60px_rgba(0,0,0,0.8)] animate-fade-in z-[100]"
              >
                {suggestions.map((suggestion, idx) => (
                  <button
                    key={idx}
                    onClick={() => selectSuggestion(suggestion.label)}
                    className="w-full text-left px-6 py-4 hover:bg-white/5 transition-colors flex flex-col border-b border-white/5 last:border-0"
                  >
                    <span className="text-white font-bold text-base">{suggestion.label}</span>
                  </button>
                ))}
              </div>
            )}
          </form>
        </div>

        {/* Significant vertical padding (mt-24) between Search and Fast Start Nodes */}
        <div className="mt-24 w-full">
          <div className="animate-fade-in opacity-0 [animation-fill-mode:forwards]" style={{ animationDelay: '0.4s' }}>
            <span className="block text-[10px] uppercase tracking-[0.4em] font-bold text-white/20 mb-10">Fast Start Nodes</span>
            <div className="flex flex-wrap justify-center gap-4">
              {popularCities.map(city => (
                <button
                  key={city.name}
                  onClick={() => selectSuggestion(`${city.name}, ${city.country}`)}
                  className="px-7 py-3 rounded-xl bg-white/5 border border-white/10 text-[12px] font-bold uppercase tracking-widest text-white/40 hover:text-white hover:bg-white/10 hover:border-white/20 transition-all duration-300"
                >
                  {city.name}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Massive vertical gap (mt-48) before Feature Bar */}
        <div className="mt-48 w-full max-w-[1100px]">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-0 border border-white/5 rounded-[2.5rem] overflow-hidden w-full bg-white/[0.01] backdrop-blur-3xl">
            {[
              { icon: <Map className="w-6 h-6" />, title: 'Temporal Mapping', desc: 'MODIS/Landsat data since 2000' },
              { icon: <BarChart3 className="w-6 h-6" />, title: 'UHI Correlation', desc: 'LST & NDVI cross-analysis' },
              { icon: <Shield className="w-6 h-6" />, title: 'Statistical Robustness', desc: 'Getis-Ord Gi* & Moran\'s I' }
            ].map((f, i) => (
              <div key={i} className="p-14 flex flex-col items-center text-center border-white/5 md:border-r last:border-r-0 hover:bg-white/[0.02] transition-standard group">
                <div className="text-white/20 group-hover:text-purple-400 transition-standard mb-8">{f.icon}</div>
                <h3 className="font-bold text-lg mb-4 text-white tracking-tight uppercase">{f.title}</h3>
                <p className="text-sm text-white/30 font-light leading-relaxed max-w-[200px]">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="w-full max-w-[1600px] py-16 px-10 border-t border-white/5 text-[10px] uppercase tracking-[0.4em] text-white/20 flex flex-col md:flex-row justify-between items-center gap-8 mt-48">
        <div>© 2026 Google Earth Engine Intelligence</div>
        <div className="flex gap-14">
          <Link href="#" className="hover:text-white/50 transition-standard">Privacy</Link>
          <Link href="#" className="hover:text-white/50 transition-standard">Data Architecture</Link>
          <Link href="#" className="hover:text-white/50 transition-standard">Infrastructure</Link>
        </div>
      </footer>

      <style jsx global>{`
        @keyframes fade-in {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .animate-fade-in {
          animation: fade-in 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        }
      `}</style>
    </div>
  );
}
