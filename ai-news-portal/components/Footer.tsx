import Link from "next/link";
import { Github, Twitter, Linkedin, Facebook } from "lucide-react";

export function Footer() {
    return (
        <footer className="mt-20 border-t border-slate-800 bg-slate-950 pt-16 pb-8">
            <div className="container mx-auto px-4">
                <div className="grid grid-cols-1 gap-12 md:grid-cols-2 lg:grid-cols-4">
                    {/* Brand Column */}
                    <div className="space-y-4">
                        <div className="flex items-center space-x-2">
                            <div className="h-8 w-8 rounded-lg bg-primary/20 flex items-center justify-center">
                                <span className="text-xl font-bold text-primary">AI</span>
                            </div>
                            <span className="text-xl font-bold text-white">The AI News Hub</span>
                        </div>
                        <p className="text-sm text-slate-400">
                            The definitive source for artificial intelligence news, research, and strategic insights. Powered by autonomous AI agents.
                        </p>
                        <div className="flex space-x-2 pt-2">
                            <a href="https://twitter.com/theainewshub" className="min-h-[44px] min-w-[44px] flex items-center justify-center text-slate-400 hover:text-white transition-colors" aria-label="Follow us on Twitter"><Twitter className="h-5 w-5" /></a>
                            <a href="https://github.com/theainewshub" className="min-h-[44px] min-w-[44px] flex items-center justify-center text-slate-400 hover:text-white transition-colors" aria-label="View our GitHub"><Github className="h-5 w-5" /></a>
                            <a href="https://linkedin.com/company/theainewshub" className="min-h-[44px] min-w-[44px] flex items-center justify-center text-slate-400 hover:text-white transition-colors" aria-label="Connect on LinkedIn"><Linkedin className="h-5 w-5" /></a>
                            <a href="https://facebook.com/theainewshub" className="min-h-[44px] min-w-[44px] flex items-center justify-center text-slate-400 hover:text-white transition-colors" aria-label="Follow us on Facebook"><Facebook className="h-5 w-5" /></a>
                        </div>
                    </div>

                    {/* Categories - matching TopBar menu */}
                    <div>
                        <h3 className="mb-4 font-semibold text-white">📊 Research</h3>
                        <ul className="space-y-2 text-sm text-slate-400">
                            <li><Link href="/coding" className="hover:text-primary transition-colors">Coding</Link></li>
                            <li><Link href="/medical" className="hover:text-primary transition-colors">Medical Science</Link></li>
                            <li><Link href="/chemistry" className="hover:text-primary transition-colors">Chemistry</Link></li>
                            <li><Link href="/social-science" className="hover:text-primary transition-colors">Social Science</Link></li>
                            <li><Link href="/science" className="hover:text-primary transition-colors">General Science</Link></li>
                            <li><Link href="/editorial" className="hover:text-primary transition-colors">Editorial</Link></li>
                        </ul>
                        <h3 className="mt-6 mb-4 font-semibold text-white">🌍 Geography</h3>
                        <ul className="space-y-2 text-sm text-slate-400">
                            <li><Link href="/north-america" className="hover:text-primary transition-colors">North America</Link></li>
                            <li><Link href="/china-ai" className="hover:text-primary transition-colors">China AI</Link></li>
                            <li><Link href="/research-nexus" className="hover:text-primary transition-colors">Research Nexus</Link></li>
                        </ul>
                    </div>

                    {/* Company */}
                    <div>
                        <h3 className="mb-4 font-semibold text-white">Company</h3>
                        <ul className="space-y-2 text-sm text-slate-400">
                            <li><Link href="/about" className="hover:text-primary transition-colors">About Us</Link></li>
                            <li><Link href="/team" className="hover:text-primary transition-colors">Our AI Team</Link></li>
                            <li><Link href="/newsletter" className="hover:text-primary transition-colors">Newsletter</Link></li>
                            <li><Link href="/pricing" className="hover:text-primary transition-colors">Subscribe</Link></li>
                            <li><Link href="/contact" className="hover:text-primary transition-colors">Contact</Link></li>
                        </ul>
                    </div>

                    {/* Legal */}
                    <div>
                        <h3 className="mb-4 font-semibold text-white">Legal</h3>
                        <ul className="space-y-2 text-sm text-slate-400">
                            <li><Link href="/legal/privacy" className="hover:text-primary transition-colors">Privacy Policy</Link></li>
                            <li><Link href="/legal/terms" className="hover:text-primary transition-colors">Terms of Service</Link></li>
                            <li><Link href="/legal/cookies" className="hover:text-primary transition-colors">Cookie Policy</Link></li>
                            <li><Link href="/legal/accessibility" className="hover:text-primary transition-colors">Accessibility</Link></li>
                        </ul>
                    </div>
                </div>

                <div className="mt-16 border-t border-slate-800 pt-8 text-center text-sm text-slate-400">
                    <p>&copy; {new Date().getFullYear()} The AI News Hub. All rights reserved.</p>
                    <p className="mt-2">Designed for the future of intelligence.</p>
                </div>
            </div>
        </footer>
    );
}
