"use client";

import { useState, useEffect } from "react";
import { MessageCircle, Send, AlertCircle, CheckCircle2, Edit2, X } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Comment {
    id: number;
    author_name: string;
    content: string;
    timestamp: string;
    is_edited?: number;
}

interface CommentSectionProps {
    articleId: number;
}

export function CommentSection({ articleId }: CommentSectionProps) {
    const [comments, setComments] = useState<Comment[]>([]);
    const [loading, setLoading] = useState(true);
    const [submitting, setSubmitting] = useState(false);
    const [message, setMessage] = useState<{ type: 'success' | 'error', text: string } | null>(null);
    const [editingId, setEditingId] = useState<number | null>(null);
    const [editContent, setEditContent] = useState("");

    const [formData, setFormData] = useState({
        author_name: "",
        author_email: "",
        content: ""
    });

    // Load comments
    useEffect(() => {
        fetchComments();
    }, [articleId]);

    const fetchComments = async () => {
        try {
            const response = await fetch(`${API_URL}/comments/${articleId}`);
            const data = await response.json();
            // Ensure data is an array before setting (API may return error object)
            setComments(Array.isArray(data) ? data : []);
        } catch (error) {
            console.error("Failed to load comments:", error);
            setComments([]); // Reset to empty array on error
        } finally {
            setLoading(false);
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setSubmitting(true);
        setMessage(null);

        try {
            const response = await fetch(`${API_URL}/comments`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    ...formData,
                    article_id: articleId
                })
            });

            const result = await response.json();

            if (result.status === "approved") {
                setMessage({ type: 'success', text: result.message });
                setFormData({ author_name: "", author_email: "", content: "" });
                fetchComments(); // Reload comments
            } else {
                setMessage({
                    type: 'error',
                    text: result.message || "Your comment was flagged by our AI moderation system. Please ensure your comment is constructive and on-topic."
                });
            }
        } catch (error) {
            setMessage({ type: 'error', text: "Failed to post comment. Please try again." });
        } finally {
            setSubmitting(false);
        }
    };

    const handleEdit = (comment: Comment) => {
        setEditingId(comment.id);
        setEditContent(comment.content);
    };

    const handleCancelEdit = () => {
        setEditingId(null);
        setEditContent("");
    };

    const handleSaveEdit = async (commentId: number) => {
        try {
            const response = await fetch(`${API_URL}/comments/${commentId}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ content: editContent })
            });

            const result = await response.json();

            if (result.moderation_status === "approved") {
                setMessage({ type: 'success', text: 'Comment updated successfully!' });
                fetchComments();
                setEditingId(null);
            } else {
                setMessage({ type: 'error', text: result.moderation_reason || 'Edit was flagged by moderation.' });
            }
        } catch (error) {
            setMessage({ type: 'error', text: "Failed to update comment." });
        }
    };

    return (
        <section className="mt-12 border-t border-slate-800 pt-8">
            <h2 className="mb-6 flex items-center text-2xl font-bold text-white">
                <MessageCircle className="mr-2 h-6 w-6 text-primary" />
                Comments ({comments.length})
            </h2>

            {/* Comment Form */}
            <div className="mb-8 rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                <h3 className="mb-4 font-semibold text-white">Leave a Comment</h3>
                <p className="mb-4 text-sm text-slate-400">
                    All comments are moderated by AI for quality and safety before appearing.
                </p>

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                        <input
                            type="text"
                            placeholder="Your Name"
                            required
                            value={formData.author_name}
                            onChange={(e) => setFormData({ ...formData, author_name: e.target.value })}
                            className="rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-white placeholder-slate-500 focus:border-primary focus:outline-none"
                        />
                        <input
                            type="email"
                            placeholder="Your Email (not published)"
                            required
                            value={formData.author_email}
                            onChange={(e) => setFormData({ ...formData, author_email: e.target.value })}
                            className="rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-white placeholder-slate-500 focus:border-primary focus:outline-none"
                        />
                    </div>
                    <textarea
                        placeholder="Share your thoughts..."
                        required
                        rows={4}
                        value={formData.content}
                        onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                        className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-white placeholder-slate-500 focus:border-primary focus:outline-none"
                    />

                    {message && (
                        <div className={`flex items-center space-x-2 rounded-lg p-3 ${message.type === 'success' ? 'bg-green-500/10 text-green-400' : 'bg-red-500/10 text-red-400'
                            }`}>
                            {message.type === 'success' ? (
                                <CheckCircle2 className="h-5 w-5" />
                            ) : (
                                <AlertCircle className="h-5 w-5" />
                            )}
                            <span className="text-sm">{message.text}</span>
                        </div>
                    )}

                    <button
                        type="submit"
                        disabled={submitting}
                        className="flex items-center space-x-2 rounded-lg bg-primary px-6 py-2 font-medium text-slate-900 transition-all hover:bg-primary/90 disabled:opacity-50"
                    >
                        <Send className="h-4 w-4" />
                        <span>{submitting ? "Posting..." : "Post Comment"}</span>
                    </button>
                </form>
            </div>

            {/* Comments List */}
            {loading ? (
                <div className="text-center text-slate-500">Loading comments...</div>
            ) : comments.length === 0 ? (
                <div className="text-center text-slate-500 py-8">
                    No comments yet. Be the first to share your thoughts!
                </div>
            ) : (
                <div className="space-y-4">
                    {comments.map((comment) => (
                        <div key={comment.id} className="rounded-lg border border-slate-800 bg-slate-900/30 p-4">
                            <div className="mb-2 flex items-center justify-between">
                                <div className="flex items-center space-x-2">
                                    <span className="font-semibold text-white">{comment.author_name}</span>
                                    {comment.is_edited === 1 && (
                                        <span className="text-xs text-slate-500 italic">(edited)</span>
                                    )}
                                </div>
                                <div className="flex items-center space-x-2">
                                    <span className="text-sm text-slate-500">{comment.timestamp}</span>
                                    <button
                                        onClick={() => handleEdit(comment)}
                                        className="text-slate-400 hover:text-primary transition-colors"
                                        title="Edit comment"
                                    >
                                        <Edit2 className="h-4 w-4" />
                                    </button>
                                </div>
                            </div>

                            {editingId === comment.id ? (
                                <div className="space-y-2">
                                    <textarea
                                        value={editContent}
                                        onChange={(e) => setEditContent(e.target.value)}
                                        className="w-full rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-white focus:border-primary focus:outline-none"
                                        rows={3}
                                    />
                                    <div className="flex items-center space-x-2">
                                        <button
                                            onClick={() => handleSaveEdit(comment.id)}
                                            className="rounded-lg bg-primary px-4 py-1 text-sm font-medium text-slate-900 hover:bg-primary/90"
                                        >
                                            Save
                                        </button>
                                        <button
                                            onClick={handleCancelEdit}
                                            className="rounded-lg bg-slate-700 px-4 py-1 text-sm font-medium text-white hover:bg-slate-600"
                                        >
                                            <X className="h-4 w-4" />
                                        </button>
                                    </div>
                                </div>
                            ) : (
                                <p className="text-slate-300">{comment.content}</p>
                            )}
                        </div>
                    ))}
                </div>
            )}

            {/* Disqus Comments */}
            <div className="mt-12 rounded-xl border border-slate-800 bg-slate-900/50 p-6">
                <h3 className="mb-4 text-lg font-semibold text-white">Community Discussion (Disqus)</h3>
                <div id="disqus_thread"></div>
                <script
                    dangerouslySetInnerHTML={{
                        __html: `
                            var disqus_config = function () {
                                this.page.url = window.location.href;
                                this.page.identifier = 'article-${articleId}';
                            };
                            (function() {
                                var d = document, s = d.createElement('script');
                                s.src = 'https://YOUR-DISQUS-SHORTNAME.disqus.com/embed.js';
                                s.setAttribute('data-timestamp', +new Date());
                                (d.head || d.body).appendChild(s);
                            })();
                        `
                    }}
                />
            </div>
        </section>
    );
}
