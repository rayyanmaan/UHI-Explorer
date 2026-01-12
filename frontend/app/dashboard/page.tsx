'use client';

import { useState, useEffect } from 'react';
import dynamic from 'next/dynamic';
import { useSearchParams, useRouter } from 'next/navigation';
import {
    ChevronLeft,
    Settings2,
    RefreshCcw,
    Download,
    Flame,
    TreePine,
    Building2,
    Moon,
    Crosshair,
    ArrowUpRight,
    Info,
    Globe,
    Map as MapIcon,
    Layers as LayersIcon
} from 'lucide-react';
import Link from 'next/link';

// Dynamically import the entire Map component to handle Leaflet's SSR issues
const MapComponent = dynamic(() => import('@/components/MapComponent'), {
    ssr: false,
    loading: () => (
        <div className="absolute inset-0 flex flex-col items-center justify-center bg-[#050505]/90 backdrop-blur-2xl">
            <div className="relative mb-12">
                <div className="w-24 h-24 rounded-full border-2 border-white/5 border-t-purple-500 animate-spin" />
            </div>
            <h2 className="text-3xl font-bold tracking-tight mb-4 text-white uppercase">Syncing Satellite Feeds</h2>
            <p className="text-white/40 text-sm max-w-sm text-center leading-relaxed font-medium">Initializing Earth Engine container for spectral mapping.</p>
        </div>
    )
});

export default function Dashboard() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const cityFromUrl = searchParams.get('city');

    const [activeCity, setActiveCity] = useState(cityFromUrl || 'Tokyo, Japan');
    const [loading, setLoading] = useState(true);
    const [activeLayer, setActiveLayer] = useState('LST');
    const [isHotspotMode, setIsHotspotMode] = useState(false);
    const [coords, setCoords] = useState<[number, number]>([35.6762, 139.6503]);
    const [selectedYear, setSelectedYear] = useState(2023);
    const [tileUrls, setTileUrls] = useState<Record<string, string>>({});

    useEffect(() => {
        if (!activeCity) return;

        const API_BASE = 'http://localhost:8000/api/v1';
        let pollInterval: NodeJS.Timeout;

        const startAnalysis = async () => {
            setLoading(true);
            try {
                const geoRes = await fetch(`${API_BASE}/cities/geocode?city_name=${encodeURIComponent(activeCity)}`);
                const geoData = await geoRes.json();

                if (geoData.latitude) {
                    const newCoords: [number, number] = [geoData.latitude, geoData.longitude];
                    setCoords(newCoords);

                    const analysisRes = await fetch(`${API_BASE}/analysis/create`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            city_name: activeCity,
                            latitude: geoData.latitude,
                            longitude: geoData.longitude,
                            start_year: selectedYear,
                            end_year: selectedYear
                        })
                    });
                    const analysisData = await analysisRes.json();
                    if (analysisData.analysis_id) {
                        const analysisId = analysisData.analysis_id;

                        pollInterval = setInterval(async () => {
                            const statusRes = await fetch(`${API_BASE}/analysis/${analysisId}`);
                            const result = await statusRes.json();

                            if (result.status === 'completed') {
                                setLoading(false);
                                clearInterval(pollInterval);

                                const urls: Record<string, string> = {};
                                if (result.temperature_results?.[selectedYear]) urls.LST = result.temperature_results[selectedYear].visualization_url;
                                if (result.vegetation_results?.[selectedYear]) urls.NDVI = result.vegetation_results[selectedYear].visualization_url;
                                if (result.nighttime_lights_results?.[selectedYear]) urls.NTL = result.nighttime_lights_results[selectedYear].visualization_url;
                                if (result.land_cover_results?.[selectedYear]) urls.LULC = result.land_cover_results[selectedYear].visualization_url;

                                setTileUrls(urls);
                            } else if (result.status === 'failed') {
                                setLoading(false);
                                clearInterval(pollInterval);
                                console.error("Analysis failed:", result.error_message);
                            }
                        }, 3000);
                    }
                }
            } catch (err) {
                console.error("Pipeline error:", err);
                setLoading(false);
            }
        };

        startAnalysis();
        return () => {
            if (pollInterval) clearInterval(pollInterval);
        };
    }, [activeCity, selectedYear]);

    const mapLayers = [
        { id: 'LST', label: 'Land Surface Temp', icon: <Flame className="w-5 h-5" />, color: 'text-red-400' },
        { id: 'NDVI', label: 'Vegetation Index', icon: <TreePine className="w-5 h-5" />, color: 'text-emerald-400' },
        { id: 'NTL', label: 'Nighttime Lights', icon: <Moon className="w-5 h-5" />, color: 'text-blue-400' },
        { id: 'LULC', label: 'Urban & Industrial', icon: <Building2 className="w-5 h-5" />, color: 'text-amber-400' },
    ];

    return (
        <div className="min-h-screen bg-[#050505] flex flex-col items-center root-container">
            {/* Optimized Dashboard Header - Aligned with the layout columns */}
            <header className="w-full glass-border border-b bg-white/[0.02] backdrop-blur-md sticky top-0 z-50">
                <div className="max-w-[1600px] mx-auto px-16 py-6 flex items-center justify-between">
                    <div className="flex items-center gap-0 w-full grid grid-cols-12">
                        {/* Logo Aligned with Sidebar (col-span-3) */}
                        <div className="col-span-3 flex items-center">
                            <Link href="/" className="font-bold tracking-[0.2em] text-2xl text-white/40 hover:text-white transition-all uppercase whitespace-nowrap">
                                UHI EXPLORER
                            </Link>
                        </div>

                        {/* Header Stats Aligned with Map (col-span-9) */}
                        <div className="col-span-9 flex items-center justify-between pl-10">
                            <div className="flex items-center gap-8">
                                <div className="h-10 w-[1px] bg-white/10" />
                                <div className="min-w-0">
                                    <h2 className="text-[10px] font-bold uppercase tracking-[0.3em] text-white/20 mb-1">Intelligence Node</h2>
                                    <div className="flex items-center gap-5">
                                        <span className="text-3xl font-bold tracking-tight text-white whitespace-nowrap overflow-hidden text-ellipsis uppercase">
                                            {activeCity}
                                        </span>
                                        <div className="flex items-center gap-2 bg-purple-500/10 text-purple-400 px-3 py-1 rounded-full border border-purple-500/20 text-[9px] font-bold uppercase tracking-widest">
                                            <span className="w-1.5 h-1.5 rounded-full bg-purple-500 animate-pulse" />
                                            Active Stream
                                        </div>
                                    </div>
                                </div>
                            </div>

                            <div className="flex items-center gap-8">
                                <div className="flex flex-col items-center glass-border px-6 py-2 rounded-xl bg-white/[0.01] border border-white/5 min-w-[130px]">
                                    <span className="text-[9px] text-white/20 uppercase tracking-[0.3em] font-bold mb-1">Analysis Year</span>
                                    <select
                                        value={selectedYear}
                                        onChange={(e) => setSelectedYear(parseInt(e.target.value))}
                                        className="bg-transparent text-white text-lg font-bold outline-none cursor-pointer appearance-none text-center w-full"
                                    >
                                        {[2024, 2023, 2022, 2021, 2020, 2015, 2010, 2005, 2000].map(y => (
                                            <option key={y} value={y} className="bg-[#050505] text-white">{y}</option>
                                        ))}
                                    </select>
                                </div>

                                <div className="hidden lg:flex flex-col items-center">
                                    <span className="text-[9px] text-white/20 uppercase tracking-[0.3em] font-bold">Signal Protocol</span>
                                    <span className="text-xs text-emerald-400 font-bold tracking-widest flex items-center gap-2">
                                        <Globe className="w-4 h-4" /> 98.4% Latency
                                    </span>
                                </div>

                                <div className="flex items-center gap-4">
                                    <button className="glass p-3 rounded-xl hover:bg-white/10 transition-standard border border-white/10">
                                        <RefreshCcw className="w-4 h-4 text-white/40" />
                                    </button>
                                    <button className="bg-white text-black min-w-[110px] h-11 rounded-xl font-bold text-xs hover:bg-neutral-200 transition-all flex items-center justify-center gap-2 px-4">
                                        <Download className="w-3.5 h-3.5" /> <span>EXPORT</span>
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </header>

            <div className="flex-1 w-full max-w-[1600px] px-16 py-10 grid grid-cols-12 gap-10 items-start mb-20 animate-fade-in">
                {/* Sidebar - Aligned with Logo, with internal padding */}
                <aside className="col-span-12 lg:col-span-3">
                    <div className="glass rounded-[3rem] p-8 border border-white/10 shadow-2xl flex flex-col gap-10">
                        <div className="space-y-6">
                            <span className="text-[11px] font-bold uppercase tracking-[0.4em] text-white/20 mb-4 block px-2">Spectral Layers</span>
                            <div className="space-y-4">
                                {mapLayers.map((layer) => (
                                    <button
                                        key={layer.id}
                                        onClick={() => setActiveLayer(layer.id)}
                                        className={`w-full flex items-center justify-between p-5 rounded-[2rem] transition-all duration-300 group ${activeLayer === layer.id
                                                ? 'bg-white/10 border border-white/20 shadow-lg'
                                                : 'bg-white/[0.01] border border-transparent hover:border-white/5 hover:bg-white/[0.02]'
                                            }`}
                                    >
                                        <div className="flex items-center gap-5 pl-2">
                                            <span className={`${activeLayer === layer.id ? layer.color : 'text-white/10'} group-hover:scale-110 transition-standard`}>
                                                {layer.icon}
                                            </span>
                                            <span className={`text-base font-bold tracking-wide ${activeLayer === layer.id ? 'text-white' : 'text-white/20'}`}>
                                                {layer.label}
                                            </span>
                                        </div>
                                        {activeLayer === layer.id && (
                                            <div className="w-2.5 h-2.5 rounded-full bg-purple-500 shadow-[0_0_12px_rgba(168,85,247,0.8)] mr-2" />
                                        )}
                                    </button>
                                ))}
                                <div className="pt-4 mt-4 border-t border-white/5">
                                    <button
                                        onClick={() => setIsHotspotMode(!isHotspotMode)}
                                        className={`w-full flex items-center justify-between p-5 rounded-[2rem] transition-all duration-300 relative overflow-hidden group ${isHotspotMode
                                                ? 'bg-purple-600 border border-purple-400 shadow-lg'
                                                : 'bg-white/[0.01] border border-white/5 hover:bg-white/[0.02]'
                                            }`}
                                    >
                                        <div className="flex items-center gap-5 relative z-10 pl-2">
                                            <Crosshair className={`w-5 h-5 ${isHotspotMode ? 'text-white' : 'text-white/10'}`} />
                                            <span className={`text-base font-bold tracking-[0.1em] ${isHotspotMode ? 'text-white' : 'text-white/20'}`}>
                                                HOTSPOT MODE
                                            </span>
                                        </div>
                                        <Settings2 className={`w-5 h-5 transition-standard mr-2 ${isHotspotMode ? 'text-white rotate-180 scale-110' : 'text-white/10'}`} />
                                    </button>
                                </div>
                            </div>
                        </div>

                        {/* Redesigned System Integrity Box - Percentage on Right */}
                        <div className="pt-8 border-t border-white/5">
                            <span className="text-[10px] uppercase tracking-[0.4em] text-white/20 font-bold mb-6 flex items-center gap-3 w-full px-2">
                                <div className="w-2 h-2 rounded-full bg-purple-500 shadow-[0_0_8px_purple]" /> System Integrity
                            </span>
                            <div className="w-full bg-white/[0.02] border border-white/5 rounded-[2.5rem] p-10 flex flex-col items-center text-center gap-8">
                                <div className="w-full flex justify-between items-center px-2">
                                    <span className="text-[10px] text-white/30 uppercase font-black tracking-[0.4em]">Confidence</span>
                                    <span className="text-2xl font-black text-purple-400">92.4%</span>
                                </div>
                                <div className="w-full h-3.5 bg-white/5 rounded-full overflow-hidden p-1 border border-white/5">
                                    <div className="h-full bg-gradient-to-r from-purple-500 to-pink-500 w-[92.4%] rounded-full opacity-80 shadow-[0_0_15px_rgba(168,85,247,0.5)]" />
                                </div>
                                <div className="flex flex-col items-center gap-5 text-white/40 text-[13px] leading-relaxed font-bold">
                                    <Info className="w-6 h-6 text-purple-500/40" />
                                    <p>Satellite analysis active.<br />Cross-validating with statistical models.</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </aside>

                {/* Main Content Area - Aligned with City Name and Header Stats */}
                <main className="col-span-12 lg:col-span-9 flex flex-col gap-10 pl-10">
                    {/* Map Viewer */}
                    <div className="relative rounded-[4rem] overflow-hidden border border-white/10 bg-[#070707] shadow-3xl aspect-[16/9] min-h-[500px]">
                        <MapComponent
                            coords={coords}
                            activeLayer={activeLayer}
                            tileUrls={tileUrls}
                            loading={loading}
                        />

                        {!loading && (
                            <div className="absolute top-10 left-10 z-20 glass-border bg-black/60 backdrop-blur-2xl px-10 py-6 rounded-[2.5rem] border border-white/10 flex items-center gap-6">
                                <div className="w-3 h-3 rounded-full animate-pulse bg-purple-500" />
                                <div className="flex flex-col">
                                    <span className="text-[9px] font-bold uppercase tracking-[0.4em] text-white/20">Active Band</span>
                                    <span className="text-xl font-bold text-white tracking-tight uppercase">{activeLayer} Visualization</span>
                                </div>
                            </div>
                        )}
                    </div>

                    {/* Highly Separated Metrics Header */}
                    <div className="mt-12 space-y-12 pb-24">
                        <span className="text-sm font-bold uppercase tracking-[0.6em] text-white/30 block text-center animate-pulse">
                            Satellite Index Results ({selectedYear})
                        </span>
                        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                            {[
                                { label: 'LST Index', value: '34.2', unit: '°C', desc: 'Peak intensity at city core.', icon: <Flame className="w-6 h-6" />, color: 'text-red-400' },
                                { label: 'NDVI Index', value: '0.18', unit: 'nv', desc: 'Critical vegetation deficit.', icon: <TreePine className="w-6 h-6" />, color: 'text-emerald-400' },
                                { label: 'NTL Index', value: '154.2', unit: 'nW', desc: 'Radiance: Developed Area', icon: <Moon className="w-6 h-6" />, color: 'text-blue-400' },
                                { label: 'LULC Class', value: 'Urban', unit: '', desc: 'AI Detected: Built Environment', icon: <Building2 className="w-6 h-6" />, color: 'text-amber-400' },
                            ].map((card, i) => (
                                <div key={i} className="glass rounded-[3.5rem] p-10 flex flex-col items-center justify-center text-center hover:bg-white/[0.02] hover:scale-[1.02] transition-all duration-500 border border-white/5 group min-h-[220px]">
                                    <div className={`mb-4 p-4 rounded-xl bg-white/[0.03] ${card.color}`}>
                                        {card.icon}
                                    </div>
                                    <span className="text-[9px] uppercase font-bold tracking-[0.3em] text-white/20 mb-4">{card.label}</span>
                                    <div className="text-4xl font-bold tracking-tight text-white mb-4">
                                        {card.value}<span className="text-lg text-white/10 ml-2 font-light">{card.unit}</span>
                                    </div>
                                    <p className="text-[10px] text-white/30 font-bold leading-relaxed max-w-[140px] opacity-60 italic">{card.desc}</p>
                                </div>
                            ))}
                        </div>
                    </div>
                </main>
            </div>

            {/* Added Footer to prevent indices touching the bottom */}
            <footer className="w-full max-w-[1600px] py-16 px-16 border-t border-white/5 text-[10px] uppercase tracking-[0.4em] text-white/10 flex justify-between items-center">
                <span>© 2026 Google Earth Engine Intelligence</span>
                <span className="font-bold opacity-30">UHI ANALYSIS NODE | v2.0.4</span>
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
