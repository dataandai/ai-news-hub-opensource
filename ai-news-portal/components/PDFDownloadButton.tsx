"use client";

import { useState } from "react";
import { FileDown, Loader2, AlertCircle, CheckCircle } from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface PDFDownloadButtonProps {
    articleId: number;
    articleTitle: string;
}

export function PDFDownloadButton({ articleId, articleTitle }: PDFDownloadButtonProps) {
    const [isDownloading, setIsDownloading] = useState(false);
    const [status, setStatus] = useState<"idle" | "success" | "error">("idle");
    const [errorMessage, setErrorMessage] = useState("");

    const handleDownload = async () => {
        if (isDownloading) return;

        setIsDownloading(true);
        setStatus("idle");
        setErrorMessage("");

        try {
            // Use relative path - Nginx routes /api/articles/* to backend
            const response = await fetch(
                `/api/articles/${articleId}/pdf`,
                {
                    method: "GET",
                }
            );

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.detail || "Failed to generate PDF");
            }

            // Get filename from Content-Disposition header or create one
            const contentDisposition = response.headers.get("Content-Disposition");
            let filename = `AI_News_${articleId}.pdf`;

            if (contentDisposition) {
                const match = contentDisposition.match(/filename="?([^"]+)"?/);
                if (match) {
                    filename = match[1].replace(/"/g, "");
                }
            }

            // Ensure filename ends with .pdf
            if (!filename.toLowerCase().endsWith('.pdf')) {
                filename += '.pdf';
            }

            // Convert response to blob with explicit PDF type and download
            const blob = await response.blob();
            const pdfBlob = new Blob([blob], { type: 'application/pdf' });
            const url = window.URL.createObjectURL(pdfBlob);
            const link = document.createElement("a");
            link.href = url;
            link.download = filename;
            link.setAttribute('type', 'application/pdf');
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            window.URL.revokeObjectURL(url);

            setStatus("success");

            // Reset success status after 3 seconds
            setTimeout(() => {
                setStatus("idle");
            }, 3000);

        } catch (error) {
            console.error("PDF download failed:", error);
            setStatus("error");
            setErrorMessage(error instanceof Error ? error.message : "Download failed");

            // Reset error status after 5 seconds
            setTimeout(() => {
                setStatus("idle");
                setErrorMessage("");
            }, 5000);
        } finally {
            setIsDownloading(false);
        }
    };

    return (
        <div className="relative inline-block">
            <button
                onClick={handleDownload}
                disabled={isDownloading}
                className={`
                    flex items-center space-x-2 rounded-lg px-4 py-2 
                    font-medium text-sm transition-all duration-200
                    ${isDownloading
                        ? "bg-slate-700 text-slate-400 cursor-wait"
                        : status === "success"
                            ? "bg-green-500/20 text-green-400 border border-green-500/30"
                            : status === "error"
                                ? "bg-red-500/20 text-red-400 border border-red-500/30"
                                : "bg-primary/10 text-primary hover:bg-primary/20 border border-primary/30"
                    }
                `}
                title={`Download "${articleTitle}" as PDF`}
            >
                {isDownloading ? (
                    <>
                        <Loader2 className="h-4 w-4 animate-spin" />
                        <span>Generating PDF...</span>
                    </>
                ) : status === "success" ? (
                    <>
                        <CheckCircle className="h-4 w-4" />
                        <span>Downloaded!</span>
                    </>
                ) : status === "error" ? (
                    <>
                        <AlertCircle className="h-4 w-4" />
                        <span>Failed</span>
                    </>
                ) : (
                    <>
                        <FileDown className="h-4 w-4" />
                        <span>Download PDF</span>
                    </>
                )}
            </button>

            {/* Error tooltip */}
            {status === "error" && errorMessage && (
                <div className="absolute top-full left-0 mt-2 z-50">
                    <div className="bg-red-900/90 text-red-200 text-xs px-3 py-2 rounded-lg shadow-lg max-w-xs">
                        <div className="flex items-start space-x-2">
                            <AlertCircle className="h-3 w-3 mt-0.5 flex-shrink-0" />
                            <span>{errorMessage}</span>
                        </div>
                    </div>
                </div>
            )}

            {/* AI Generated badge */}
            <div className="absolute -top-2 -right-2">
                <span className="inline-flex items-center px-1.5 py-0.5 rounded-full text-[10px] font-medium bg-amber-500/20 text-amber-400 border border-amber-500/30">
                    AI
                </span>
            </div>
        </div>
    );
}
