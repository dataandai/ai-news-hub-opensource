"use client";

import React from 'react';
import { motion } from 'framer-motion';
import { Sparkles, Cpu, ShieldCheck } from 'lucide-react';
import Link from 'next/link';

const agents = [
    { name: 'MEDICAL', icon: '🏥', color: 'rose', delay: 1.0, href: '/medical' },
    { name: 'CHEMISTRY', icon: '⚗️', color: 'teal', delay: 1.1, href: '/science' },
    { name: 'SOCIAL', icon: '🧠', color: 'violet', delay: 1.2, href: '/social-science' },
    { name: 'SCIENCE', icon: '🌍', color: 'cyan', delay: 1.3, href: '/science' },
    { name: 'CODING', icon: '💻', color: 'green', delay: 1.4, href: '/coding' },
    { name: 'ARXIV', icon: '📚', color: 'blue', delay: 1.5, href: '/research' },
    { name: 'CHINA', icon: '🇨🇳', color: 'red', delay: 1.6, href: '/research-nexus' },
    { name: 'N.AMERICA', icon: '🌎', color: 'amber', delay: 1.7, href: '/research-nexus' }
];

const databases = [
    { name: 'PubMed', icon: '📄' },
    { name: 'arXiv', icon: '📖' },
    { name: 'ChemRxiv', icon: '🧪' },
    { name: 'PsyArXiv', icon: '🧬' },
    { name: 'bioRxiv', icon: '🔬' },
    { name: 'Web', icon: '🌐' },
    { name: 'GitHub', icon: '💾' }
];

export function HeroAnimation() {
    return (
        <div className="w-full h-auto min-h-[600px] md:min-h-[900px] flex items-center justify-center bg-gradient-to-b from-slate-900 via-slate-800 to-slate-900 overflow-hidden relative rounded-3xl border border-slate-700 mb-8 md:mb-12 py-16 md:py-24">

            {/* Animated Background Grid */}
            <div className="absolute inset-0 bg-[linear-gradient(to_right,#80808012_1px,transparent_1px),linear-gradient(to_bottom,#80808012_1px,transparent_1px)] bg-[size:24px_24px]" />
            <motion.div
                className="absolute inset-0 bg-gradient-to-r from-purple-500/10 via-cyan-500/10 to-amber-500/10"
                animate={{ backgroundPosition: ['0% 50%', '100% 50%', '0% 50%'] }}
                transition={{ duration: 10, repeat: Infinity, ease: "linear" }}
            />

            <div className="relative z-10 w-full max-w-4xl px-4 flex flex-col items-center gap-8 md:gap-12">

                {/* --- LAYER 1: Data Sources --- */}
                <div className="flex flex-wrap justify-center gap-3 md:gap-6">
                    {databases.map((db, i) => (
                        <motion.div
                            key={db.name}
                            initial={{ opacity: 0, y: -30, scale: 0 }}
                            animate={{ opacity: 1, y: 0, scale: 1 }}
                            transition={{ delay: 0.2 + i * 0.1, type: "spring" }}
                            className="relative group flex flex-col items-center"
                        >
                            <motion.div
                                animate={{
                                    boxShadow: [
                                        '0 0 20px rgba(59, 130, 246, 0.3)',
                                        '0 0 40px rgba(147, 51, 234, 0.5)',
                                        '0 0 20px rgba(59, 130, 246, 0.3)'
                                    ]
                                }}
                                transition={{ duration: 3, repeat: Infinity }}
                                className="w-10 h-10 md:w-14 md:h-14 bg-slate-800 rounded-lg md:rounded-xl border border-slate-600 flex items-center justify-center shadow-xl z-10"
                            >
                                <span className="text-lg md:text-2xl">{db.icon}</span>
                            </motion.div>
                            <span className="absolute -bottom-6 text-[10px] md:text-xs font-mono text-slate-500 opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
                                {db.name}
                            </span>

                            {/* Connection Line Down */}
                            <motion.div
                                initial={{ height: 0 }}
                                animate={{ height: 40 }}
                                transition={{ delay: 1, duration: 0.5 }}
                                className="absolute top-full w-0.5 bg-gradient-to-b from-slate-600 to-transparent"
                            />
                        </motion.div>
                    ))}
                </div>

                {/* --- LAYER 2: Editor AI Hub --- */}
                <div className="relative z-20">
                    <motion.div
                        initial={{ scale: 0, rotate: -180 }}
                        animate={{ scale: 1, rotate: 0 }}
                        transition={{ type: "spring", duration: 1.2, delay: 0.8 }}
                        className="relative"
                    >
                        {/* Pulsing glow */}
                        <motion.div
                            animate={{
                                scale: [1, 1.2, 1],
                                opacity: [0.3, 0.6, 0.3]
                            }}
                            transition={{ duration: 2, repeat: Infinity }}
                            className="absolute inset-0 bg-gradient-to-r from-purple-500 to-cyan-500 blur-3xl rounded-full"
                        />

                        {/* Editor Icon - Clickable */}
                        <Link href="/editorial" className="block group">
                            <div className="relative w-24 h-24 md:w-32 md:h-32 bg-gradient-to-br from-slate-900 to-slate-800 rounded-2xl md:rounded-3xl border-2 md:border-4 border-purple-500 flex items-center justify-center shadow-2xl transition-all duration-300 group-hover:scale-110 group-hover:border-cyan-400 cursor-pointer">
                                <Cpu className="w-12 h-12 md:w-16 md:h-16 text-purple-400 group-hover:text-cyan-400 transition-colors" />
                                <div className="absolute -bottom-8 md:-bottom-10 text-sm md:text-base font-black text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-cyan-400 tracking-widest uppercase whitespace-nowrap group-hover:from-cyan-400 group-hover:to-purple-400">
                                    Editor AI
                                </div>
                            </div>
                        </Link>

                        {/* Rotating ring */}
                        <motion.div
                            animate={{ rotate: 360 }}
                            transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
                            className="absolute inset-0 w-24 h-24 md:w-32 md:h-32"
                        >
                            {[...Array(8)].map((_, i) => (
                                <div
                                    key={i}
                                    className="absolute w-2 h-2 bg-purple-400 rounded-full blur-[1px]"
                                    style={{
                                        top: '50%',
                                        left: '50%',
                                        transform: `rotate(${i * 45}deg) translateY(-100px)`
                                    }}
                                />
                            ))}
                        </motion.div>
                    </motion.div>
                </div>

                {/* --- LAYER 3: Agents Grid --- */}
                <div className="flex flex-wrap justify-center gap-4 md:gap-8 max-w-3xl">
                    {agents.map((agent, i) => (
                        <motion.div
                            key={agent.name}
                            initial={{ opacity: 0, y: 30, scale: 0.5 }}
                            animate={{ opacity: 1, y: 0, scale: 1 }}
                            transition={{ delay: agent.delay, type: "spring", stiffness: 200 }}
                            className="flex flex-col items-center gap-2 group relative"
                        >
                            {/* Connection Line Up */}
                            <motion.div
                                initial={{ height: 0 }}
                                animate={{ height: 40 }}
                                transition={{ delay: 1, duration: 0.5 }}
                                className="absolute bottom-full w-0.5 bg-gradient-to-t from-slate-600 to-transparent"
                            />

                            <Link href={agent.href}>
                                <motion.div
                                    whileHover={{ scale: 1.15, rotate: [0, -5, 5, 0] }}
                                    whileTap={{ scale: 0.95 }}
                                    className={`w-14 h-14 md:w-20 md:h-20 bg-gradient-to-br from-slate-800 to-slate-900 rounded-xl md:rounded-2xl border-2 border-${agent.color}-500 flex items-center justify-center shadow-xl relative overflow-hidden cursor-pointer transition-all duration-300 hover:shadow-${agent.color}-500/50 hover:shadow-2xl`}
                                >
                                    <motion.div
                                        animate={{ x: [-100, 100] }}
                                        transition={{ duration: 2, repeat: Infinity, repeatDelay: 3 }}
                                        className="absolute inset-0 w-8 h-full bg-gradient-to-r from-transparent via-white/10 to-transparent skew-x-12"
                                    />
                                    <span className="text-2xl md:text-4xl relative z-10">{agent.icon}</span>
                                </motion.div>
                            </Link>
                            <span className="text-[10px] md:text-xs font-black text-slate-400 tracking-wider bg-slate-900/80 px-2 py-0.5 rounded border border-slate-800 group-hover:text-white group-hover:border-slate-600 transition-colors">
                                {agent.name}
                            </span>
                        </motion.div>
                    ))}
                </div>

                {/* --- LAYER 4: Output & QC --- */}
                <div className="flex flex-col md:flex-row items-center gap-6 md:gap-12 mt-4">
                    {/* QC Badge */}
                    <motion.div
                        initial={{ scale: 0 }}
                        animate={{ scale: 1 }}
                        transition={{ delay: 2.5, type: "spring" }}
                        className="relative"
                    >
                        <div className="flex items-center gap-3 bg-green-500/10 border-2 border-green-500/50 px-6 py-3 rounded-full shadow-xl backdrop-blur-sm">
                            <ShieldCheck className="w-6 h-6 text-green-400" />
                            <span className="text-sm font-black text-green-400 uppercase tracking-wider">QC Verified</span>
                        </div>
                    </motion.div>

                    {/* Arrow */}
                    <motion.div
                        initial={{ height: 0, width: 0 }}
                        animate={{ height: 40, width: 2 }} // Vertical line for mobile default
                        className="bg-gradient-to-b from-green-500/50 to-amber-500/50 md:hidden"
                    />
                    <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: 60 }}
                        className="h-1 bg-gradient-to-r from-green-500/50 to-amber-500/50 hidden md:block"
                    />

                    {/* Premium Publication */}
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 3.5 }}
                        className="relative group cursor-pointer"
                    >
                        <div className="absolute -inset-1 bg-gradient-to-r from-amber-500 via-purple-600 to-cyan-500 rounded-2xl blur opacity-30 group-hover:opacity-70 transition-opacity" />
                        <div className="relative w-72 h-24 bg-slate-900 rounded-xl border border-slate-700 p-4 flex items-center gap-4 shadow-2xl">
                            <div className="w-14 h-14 rounded-lg bg-gradient-to-br from-amber-500 to-purple-600 flex items-center justify-center">
                                <Sparkles className="w-7 h-7 text-white" />
                            </div>
                            <div>
                                <div className="text-xs font-black text-amber-400 uppercase tracking-widest mb-1">Premium</div>
                                <div className="text-lg font-bold text-white leading-none mb-1">Publication</div>
                                <div className="text-[10px] text-slate-400">Peer-Reviewed Analysis</div>
                            </div>
                        </div>
                    </motion.div>
                </div>

            </div>
        </div>
    );
}
