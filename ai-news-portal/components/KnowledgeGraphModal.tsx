"use client";

import React, { useEffect, useRef, useState } from 'react';
import { X, ZoomIn, ZoomOut, Maximize2, RotateCcw, Brain } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import cytoscape, { Core, NodeSingular } from 'cytoscape';

interface Node {
    id: string;
    label: string;
    type: 'paper' | 'concept' | 'author' | 'metric' | 'topic' | 'source' | 'action';
    [key: string]: any;
}

interface Link {
    source: string;
    target: string;
    relation?: string;
}

interface GraphData {
    nodes: Node[];
    links: Link[];
    edges?: Link[];  // Some graph data uses 'edges' instead of 'links'
}

interface KnowledgeGraphModalProps {
    isOpen: boolean;
    onClose: () => void;
    data: string | GraphData | null;
    title?: string;
}

// Color mapping for node types - matching existing theme
const nodeColors: Record<string, { bg: string; border: string; text: string }> = {
    topic: { bg: '#ef4444', border: '#fca5a5', text: '#ffffff' },
    concept: { bg: '#3b82f6', border: '#93c5fd', text: '#ffffff' },
    source: { bg: '#10b981', border: '#6ee7b7', text: '#ffffff' },
    paper: { bg: '#3b82f6', border: '#93c5fd', text: '#ffffff' },
    action: { bg: '#f59e0b', border: '#fcd34d', text: '#1f2937' },
    metric: { bg: '#f59e0b', border: '#fcd34d', text: '#1f2937' },
    author: { bg: '#10b981', border: '#6ee7b7', text: '#ffffff' },
    default: { bg: '#a855f7', border: '#d8b4fe', text: '#ffffff' },
};

export function KnowledgeGraphModal({ isOpen, onClose, data, title }: KnowledgeGraphModalProps) {
    const containerRef = useRef<HTMLDivElement>(null);
    const cyRef = useRef<Core | null>(null);
    const [selectedNode, setSelectedNode] = useState<any>(null);
    const [isFullscreen, setIsFullscreen] = useState(false);

    useEffect(() => {
        if (!isOpen || !containerRef.current || !data) return;

        // Parse data
        let graphData: GraphData;
        try {
            graphData = typeof data === 'string' ? JSON.parse(data) : data;
        } catch (e) {
            console.error("Failed to parse graph data", e);
            return;
        }

        // Transform nodes for Cytoscape
        const elements = [
            // Nodes
            ...(graphData.nodes || []).map((node: any) => ({
                data: {
                    id: node.id,
                    label: node.label || node.id,
                    type: node.group || node.type || 'concept',
                },
            })),
            // Edges
            ...(graphData.edges || graphData.links || []).map((edge: any, i: number) => ({
                data: {
                    id: `edge-${i}`,
                    source: edge.source,
                    target: edge.target,
                    label: edge.relation || edge.label || '',
                },
            })),
        ];

        // Initialize Cytoscape
        cyRef.current = cytoscape({
            container: containerRef.current,
            elements,
            style: [
                // Node styling - using 'as any' to bypass Cytoscape strict type checking
                {
                    selector: 'node',
                    style: {
                        'label': 'data(label)',
                        'text-wrap': 'wrap',
                        'text-max-width': '120px',
                        'font-size': '12px',
                        'font-weight': 600,
                        'font-family': 'Inter, system-ui, sans-serif',
                        'text-valign': 'bottom',
                        'text-halign': 'center',
                        'text-margin-y': 8,
                        'color': '#e2e8f0',
                        'text-background-color': 'rgba(15, 23, 42, 0.9)',
                        'text-background-opacity': 1,
                        'text-background-padding': '4px',
                        'text-background-shape': 'roundrectangle',
                        'background-color': (node: NodeSingular) => {
                            const type = node.data('type') || 'default';
                            return nodeColors[type]?.bg || nodeColors.default.bg;
                        },
                        'border-width': 3,
                        'border-color': (node: NodeSingular) => {
                            const type = node.data('type') || 'default';
                            return nodeColors[type]?.border || nodeColors.default.border;
                        },
                        'width': 40,
                        'height': 40,
                        'transition-property': 'background-color, border-color, width, height',
                        'transition-duration': '0.2s',
                    },
                },
                // Topic nodes are larger
                {
                    selector: 'node[type="topic"]',
                    style: {
                        'width': 55,
                        'height': 55,
                        'font-size': '14px',
                        'font-weight': '700',
                    },
                },
                // Hover state
                {
                    selector: 'node:active, node:selected',
                    style: {
                        'border-width': 5,
                        'width': 50,
                        'height': 50,
                        'overlay-opacity': 0,
                    },
                },
                // Edge styling
                {
                    selector: 'edge',
                    style: {
                        'width': 2,
                        'line-color': 'rgba(148, 163, 184, 0.4)',
                        'target-arrow-color': 'rgba(148, 163, 184, 0.6)',
                        'target-arrow-shape': 'triangle',
                        'curve-style': 'bezier',
                        'arrow-scale': 0.8,
                        'label': 'data(label)',
                        'font-size': '10px',
                        'color': '#64748b',
                        'text-rotation': 'autorotate',
                        'text-margin-y': -10,
                        'text-background-color': 'rgba(15, 23, 42, 0.8)',
                        'text-background-opacity': 1,
                        'text-background-padding': '2px',
                        'transition-property': 'line-color, width',
                        'transition-duration': '0.2s',
                    },
                },
                // Highlighted edges (connected to selected node)
                {
                    selector: 'edge.highlighted',
                    style: {
                        'width': 3,
                        'line-color': '#00d9ff',
                        'target-arrow-color': '#00d9ff',
                    },
                },
                // Faded nodes/edges
                {
                    selector: '.faded',
                    style: {
                        'opacity': 0.2,
                    },
                },
            ] as any,
            layout: {
                name: 'cose',
                animate: true,
                animationDuration: 800,
                animationEasing: 'ease-out',
                nodeRepulsion: () => 8000,
                idealEdgeLength: () => 120,
                nodeOverlap: 30,
                gravity: 0.5,
                numIter: 1000,
                coolingFactor: 0.95,
                minTemp: 1.0,
            } as any,
            minZoom: 0.2,
            maxZoom: 3,
            wheelSensitivity: 0.3,
        });

        const cy = cyRef.current;

        // Event handlers
        cy.on('tap', 'node', (evt) => {
            const node = evt.target;
            setSelectedNode({
                id: node.id(),
                label: node.data('label'),
                type: node.data('type'),
                connections: node.connectedEdges().length,
            });

            // Highlight connected nodes/edges
            cy.elements().removeClass('highlighted faded');
            const neighborhood = node.closedNeighborhood();
            cy.elements().addClass('faded');
            neighborhood.removeClass('faded');
            node.connectedEdges().addClass('highlighted');
        });

        cy.on('tap', (evt) => {
            if (evt.target === cy) {
                // Clicked on background
                setSelectedNode(null);
                cy.elements().removeClass('highlighted faded');
            }
        });

        // Double click to center on node
        cy.on('dbltap', 'node', (evt) => {
            const node = evt.target;
            cy.animate({
                center: { eles: node },
                zoom: 2,
            }, {
                duration: 500,
                easing: 'ease-out',
            });
        });

        return () => {
            cyRef.current?.destroy();
            cyRef.current = null;
        };
    }, [isOpen, data]);

    const handleZoomIn = () => {
        cyRef.current?.zoom({
            level: cyRef.current.zoom() * 1.3,
            renderedPosition: { x: containerRef.current!.clientWidth / 2, y: containerRef.current!.clientHeight / 2 },
        });
    };

    const handleZoomOut = () => {
        cyRef.current?.zoom({
            level: cyRef.current.zoom() / 1.3,
            renderedPosition: { x: containerRef.current!.clientWidth / 2, y: containerRef.current!.clientHeight / 2 },
        });
    };

    const handleReset = () => {
        cyRef.current?.fit(undefined, 50);
        cyRef.current?.elements().removeClass('highlighted faded');
        setSelectedNode(null);
    };

    const handleRelayout = () => {
        cyRef.current?.layout({
            name: 'cose',
            animate: true,
            animationDuration: 800,
            nodeRepulsion: () => 8000,
            idealEdgeLength: () => 120,
        } as any).run();
    };

    if (!isOpen) return null;

    return (
        <AnimatePresence>
            <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="fixed inset-0 z-50 flex items-center justify-center bg-black/90 backdrop-blur-md p-4"
                onClick={onClose}
            >
                <motion.div
                    initial={{ scale: 0.95, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    exit={{ scale: 0.95, opacity: 0 }}
                    className={`${isFullscreen ? 'w-full h-full' : 'w-full max-w-6xl max-h-[90vh]'} bg-[#050510] rounded-2xl border border-slate-800 shadow-2xl overflow-hidden flex flex-col relative`}
                    onClick={(e) => e.stopPropagation()}
                >
                    {/* Header */}
                    <div className="absolute top-6 left-6 z-10 bg-[#141423]/90 backdrop-blur-md border border-white/10 p-5 rounded-xl max-w-xs pointer-events-none select-none">
                        <div className="flex items-center gap-3 mb-2">
                            <div className="w-8 h-8 rounded-lg bg-blue-500/20 flex items-center justify-center border border-blue-500/30">
                                <Brain className="w-5 h-5 text-blue-400" />
                            </div>
                            <h2 className="text-lg font-bold bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
                                Knowledge Graph
                            </h2>
                        </div>
                        <p className="text-xs text-slate-400 leading-relaxed">
                            Click nodes to explore connections. Double-click to focus. Drag to pan.
                        </p>

                        {/* Legend */}
                        <div className="mt-4 flex flex-wrap gap-3">
                            <div className="flex items-center gap-1.5 text-[10px] text-slate-300">
                                <span className="w-3 h-3 rounded-full bg-[#ef4444] shadow-[0_0_8px_#ef4444]"></span> Topic
                            </div>
                            <div className="flex items-center gap-1.5 text-[10px] text-slate-300">
                                <span className="w-3 h-3 rounded-full bg-[#3b82f6] shadow-[0_0_8px_#3b82f6]"></span> Concept
                            </div>
                            <div className="flex items-center gap-1.5 text-[10px] text-slate-300">
                                <span className="w-3 h-3 rounded-full bg-[#10b981] shadow-[0_0_8px_#10b981]"></span> Source
                            </div>
                            <div className="flex items-center gap-1.5 text-[10px] text-slate-300">
                                <span className="w-3 h-3 rounded-full bg-[#f59e0b] shadow-[0_0_8px_#f59e0b]"></span> Action
                            </div>
                        </div>
                    </div>

                    {/* Close Button */}
                    <button
                        onClick={onClose}
                        className="absolute top-4 right-4 z-50 p-3 bg-slate-900/90 hover:bg-slate-800 border border-slate-700 hover:border-slate-600 rounded-lg text-slate-300 hover:text-white transition-all shadow-lg backdrop-blur-sm"
                        aria-label="Close"
                    >
                        <X className="w-6 h-6" />
                    </button>

                    {/* Selected Node Info Panel */}
                    {selectedNode && (
                        <motion.div
                            initial={{ x: 20, opacity: 0 }}
                            animate={{ x: 0, opacity: 1 }}
                            className="absolute top-6 right-20 z-10 bg-[#141423]/95 backdrop-blur-md border border-white/10 p-4 rounded-xl w-64"
                        >
                            <h3 className="font-bold text-white mb-2 text-sm">{selectedNode.label}</h3>
                            <div className="space-y-1 text-xs text-slate-400">
                                <p>Type: <span className="text-primary capitalize">{selectedNode.type}</span></p>
                                <p>Connections: <span className="text-primary">{selectedNode.connections}</span></p>
                            </div>
                        </motion.div>
                    )}

                    {/* Controls */}
                    <div className="absolute bottom-6 right-6 z-10 flex flex-col gap-2">
                        <div className="flex gap-2 bg-slate-900/90 backdrop-blur-sm rounded-xl p-2 border border-slate-700">
                            <button
                                onClick={handleZoomIn}
                                className="p-2 bg-white/5 hover:bg-white/20 border border-white/10 rounded-lg text-slate-400 hover:text-white transition-all"
                                title="Zoom In"
                            >
                                <ZoomIn className="w-5 h-5" />
                            </button>
                            <button
                                onClick={handleZoomOut}
                                className="p-2 bg-white/5 hover:bg-white/20 border border-white/10 rounded-lg text-slate-400 hover:text-white transition-all"
                                title="Zoom Out"
                            >
                                <ZoomOut className="w-5 h-5" />
                            </button>
                            <button
                                onClick={handleReset}
                                className="p-2 bg-white/5 hover:bg-white/20 border border-white/10 rounded-lg text-slate-400 hover:text-white transition-all"
                                title="Reset View"
                            >
                                <Maximize2 className="w-5 h-5" />
                            </button>
                            <button
                                onClick={handleRelayout}
                                className="p-2 bg-white/5 hover:bg-white/20 border border-white/10 rounded-lg text-slate-400 hover:text-white transition-all"
                                title="Re-arrange Nodes"
                            >
                                <RotateCcw className="w-5 h-5" />
                            </button>
                        </div>
                        <p className="text-[10px] text-slate-500 text-center">
                            Scroll to zoom • Drag to pan • Click node to explore
                        </p>
                    </div>

                    {/* Cytoscape Container */}
                    <div
                        ref={containerRef}
                        className="flex-1 w-full h-full min-h-[500px] cursor-grab active:cursor-grabbing"
                        style={{ background: 'radial-gradient(ellipse at center, #0a0a1a 0%, #050510 100%)' }}
                    />
                </motion.div>
            </motion.div>
        </AnimatePresence>
    );
}
