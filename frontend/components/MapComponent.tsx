'use client';

import { useEffect } from 'react';
import { MapContainer, TileLayer, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { Globe } from 'lucide-react';

// Sub-component to handle map view updates
function MapView({ center, zoom }: { center: [number, number], zoom: number }) {
    const map = useMap();
    useEffect(() => {
        if (center) {
            map.setView(center, zoom);
        }
    }, [center, zoom, map]);
    return null;
}

interface MapComponentProps {
    coords: [number, number];
    activeLayer: string;
    tileUrls: Record<string, string>;
    loading: boolean;
}

export default function MapComponent({ coords, activeLayer, tileUrls, loading }: MapComponentProps) {
    if (loading) {
        return (
            <div className="absolute inset-0 z-20 flex flex-col items-center justify-center bg-[#050505]/90 backdrop-blur-2xl">
                <div className="relative mb-12">
                    <div className="w-28 h-28 rounded-full border-2 border-white/5 border-t-purple-500 animate-spin" />
                    <div className="absolute inset-0 flex items-center justify-center">
                        <Globe className="w-8 h-8 text-white/20" />
                    </div>
                </div>
                <h2 className="text-3xl font-black tracking-tighter mb-4 text-white uppercase">Syncing Satellite Feeds</h2>
                <p className="text-white/40 text-sm max-w-sm text-center leading-relaxed">Retrieving spectral bands for the selected city and timeframe.</p>

                <div className="mt-16 flex gap-3 w-full max-w-sm px-10">
                    {['LST', 'NDVI', 'NTL', 'LULC'].map(band => (
                        <div key={band} className="flex-1 h-1.5 rounded-full bg-white/5 overflow-hidden">
                            <div className="h-full bg-purple-500/40 w-full animate-pulse" />
                        </div>
                    ))}
                </div>
            </div>
        );
    }

    return (
        <div className="absolute inset-0 z-10 overflow-hidden rounded-[5rem]">
            <MapContainer
                center={coords}
                zoom={12}
                className="w-full h-full"
                zoomControl={false}
                scrollWheelZoom={true}
            >
                <TileLayer
                    url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
                />

                {tileUrls[activeLayer] && (
                    <TileLayer
                        url={tileUrls[activeLayer]}
                        opacity={0.8}
                        key={`${activeLayer}-${tileUrls[activeLayer]}`}
                    />
                )}

                <MapView center={coords} zoom={12} />
            </MapContainer>
        </div>
    );
}
