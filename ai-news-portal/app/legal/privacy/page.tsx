"use client";

import { useState } from "react";
import { Shield, Mail, MapPin, Phone, Globe } from "lucide-react";

export default function PrivacyPolicyPage() {
    const [lang, setLang] = useState<"en" | "es">("en");

    const content = {
        en: {
            title: "Privacy Policy",
            lastUpdated: "Last updated: December 2024",
            intro: "At The AI News Hub, we are committed to protecting your privacy and ensuring the security of your personal information. This Privacy Policy explains how we collect, use, disclose, and safeguard your information when you visit our website.",
            sections: [
                {
                    title: "1. Information We Collect",
                    content: `We may collect information about you in various ways:
                    
**Personal Data:** When you subscribe to our newsletter or create an account, we collect your email address and any other information you voluntarily provide.

**Usage Data:** We automatically collect information about your device, including IP address, browser type, operating system, referring URLs, and pages visited.

**Cookies:** We use cookies and similar tracking technologies to enhance your experience. See our Cookie Policy for more details.`
                },
                {
                    title: "2. How We Use Your Information",
                    content: `We use the information we collect to:
• Provide, operate, and maintain our website
• Send you newsletters and updates (if subscribed)
• Improve and personalize your experience
• Analyze usage patterns and trends
• Comply with legal obligations`
                },
                {
                    title: "3. Legal Basis for Processing (GDPR)",
                    content: `Under the General Data Protection Regulation (GDPR), we process your data based on:
• **Consent:** When you subscribe to our newsletter
• **Legitimate Interests:** To operate and improve our services
• **Legal Obligation:** To comply with applicable laws`
                },
                {
                    title: "4. Data Retention",
                    content: "We retain your personal data only for as long as necessary to fulfill the purposes for which it was collected, or as required by law. Newsletter subscriptions are retained until you unsubscribe."
                },
                {
                    title: "5. Your Rights",
                    content: `Under GDPR and Spanish data protection law (LOPDGDD), you have the right to:
• Access your personal data
• Rectify inaccurate data
• Request erasure of your data
• Restrict processing
• Data portability
• Object to processing
• Withdraw consent at any time

To exercise these rights, contact us at info@theainewshub.com`
                },
                {
                    title: "6. Data Security",
                    content: "We implement appropriate technical and organizational measures to protect your personal data against unauthorized access, alteration, disclosure, or destruction. Our website uses SSL encryption for all data transmissions."
                },
                {
                    title: "7. Third-Party Services",
                    content: "We may use third-party services that collect, monitor, and analyze data. These include analytics providers and email service providers. Each third party has their own privacy policy governing how they use information."
                },
                {
                    title: "8. International Data Transfers",
                    content: "Your data may be transferred to and processed in countries outside the European Economic Area. When this occurs, we ensure appropriate safeguards are in place to protect your data in accordance with GDPR requirements."
                },
                {
                    title: "9. Children's Privacy",
                    content: "Our service is not directed to individuals under 16 years of age. We do not knowingly collect personal data from children."
                },
                {
                    title: "10. Changes to This Policy",
                    content: "We may update this Privacy Policy from time to time. We will notify you of any changes by posting the new Privacy Policy on this page and updating the 'Last updated' date."
                }
            ]
        },
        es: {
            title: "Política de Privacidad",
            lastUpdated: "Última actualización: Diciembre 2024",
            intro: "En The AI News Hub, estamos comprometidos con la protección de su privacidad y la seguridad de su información personal. Esta Política de Privacidad explica cómo recopilamos, usamos, divulgamos y protegemos su información cuando visita nuestro sitio web.",
            sections: [
                {
                    title: "1. Información que Recopilamos",
                    content: `Podemos recopilar información sobre usted de varias maneras:
                    
**Datos Personales:** Cuando se suscribe a nuestro boletín o crea una cuenta, recopilamos su dirección de correo electrónico y cualquier otra información que proporcione voluntariamente.

**Datos de Uso:** Recopilamos automáticamente información sobre su dispositivo, incluyendo dirección IP, tipo de navegador, sistema operativo, URLs de referencia y páginas visitadas.

**Cookies:** Utilizamos cookies y tecnologías de seguimiento similares para mejorar su experiencia. Consulte nuestra Política de Cookies para más detalles.`
                },
                {
                    title: "2. Cómo Usamos Su Información",
                    content: `Usamos la información que recopilamos para:
• Proporcionar, operar y mantener nuestro sitio web
• Enviarle boletines y actualizaciones (si está suscrito)
• Mejorar y personalizar su experiencia
• Analizar patrones y tendencias de uso
• Cumplir con obligaciones legales`
                },
                {
                    title: "3. Base Legal para el Tratamiento (RGPD)",
                    content: `Bajo el Reglamento General de Protección de Datos (RGPD), procesamos sus datos basándonos en:
• **Consentimiento:** Cuando se suscribe a nuestro boletín
• **Intereses Legítimos:** Para operar y mejorar nuestros servicios
• **Obligación Legal:** Para cumplir con las leyes aplicables`
                },
                {
                    title: "4. Conservación de Datos",
                    content: "Conservamos sus datos personales solo durante el tiempo necesario para cumplir con los fines para los que fueron recopilados, o según lo exija la ley. Las suscripciones al boletín se conservan hasta que se dé de baja."
                },
                {
                    title: "5. Sus Derechos",
                    content: `Bajo el RGPD y la ley española de protección de datos (LOPDGDD), usted tiene derecho a:
• Acceder a sus datos personales
• Rectificar datos inexactos
• Solicitar la supresión de sus datos
• Limitar el tratamiento
• Portabilidad de datos
• Oponerse al tratamiento
• Retirar el consentimiento en cualquier momento

Para ejercer estos derechos, contáctenos en info@theainewshub.com`
                },
                {
                    title: "6. Seguridad de los Datos",
                    content: "Implementamos medidas técnicas y organizativas apropiadas para proteger sus datos personales contra el acceso no autorizado, alteración, divulgación o destrucción. Nuestro sitio web utiliza encriptación SSL para todas las transmisiones de datos."
                },
                {
                    title: "7. Servicios de Terceros",
                    content: "Podemos utilizar servicios de terceros que recopilan, monitorizan y analizan datos. Estos incluyen proveedores de análisis y servicios de correo electrónico. Cada tercero tiene su propia política de privacidad que rige cómo utilizan la información."
                },
                {
                    title: "8. Transferencias Internacionales de Datos",
                    content: "Sus datos pueden ser transferidos y procesados en países fuera del Espacio Económico Europeo. Cuando esto ocurre, nos aseguramos de que existan las salvaguardas apropiadas para proteger sus datos de acuerdo con los requisitos del RGPD."
                },
                {
                    title: "9. Privacidad de los Menores",
                    content: "Nuestro servicio no está dirigido a personas menores de 16 años. No recopilamos conscientemente datos personales de niños."
                },
                {
                    title: "10. Cambios en Esta Política",
                    content: "Podemos actualizar esta Política de Privacidad de vez en cuando. Le notificaremos cualquier cambio publicando la nueva Política de Privacidad en esta página y actualizando la fecha de 'Última actualización'."
                }
            ]
        }
    };

    const t = content[lang];

    return (
        <div className="mx-auto max-w-4xl py-8 px-4">
            {/* Language Toggle */}
            <div className="flex justify-end mb-6 space-x-2">
                <button
                    onClick={() => setLang("en")}
                    className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${lang === "en" ? "bg-primary text-white" : "bg-slate-800 text-slate-400 hover:bg-slate-700"
                        }`}
                >
                    English
                </button>
                <button
                    onClick={() => setLang("es")}
                    className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${lang === "es" ? "bg-primary text-white" : "bg-slate-800 text-slate-400 hover:bg-slate-700"
                        }`}
                >
                    Español
                </button>
            </div>

            {/* Header */}
            <div className="text-center mb-12">
                <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-primary/10 mb-4">
                    <Shield className="w-8 h-8 text-primary" />
                </div>
                <h1 className="text-4xl font-bold text-white mb-2">{t.title}</h1>
                <p className="text-slate-400">{t.lastUpdated}</p>
            </div>

            {/* Intro */}
            <div className="bg-slate-900/50 border border-slate-800 rounded-xl p-6 mb-8">
                <p className="text-slate-300 leading-relaxed">{t.intro}</p>
            </div>

            {/* Sections */}
            <div className="space-y-8">
                {t.sections.map((section, index) => (
                    <section key={index} className="border-b border-slate-800 pb-8 last:border-0">
                        <h2 className="text-xl font-bold text-white mb-4">{section.title}</h2>
                        <div className="text-slate-400 leading-relaxed whitespace-pre-line">
                            {section.content}
                        </div>
                    </section>
                ))}
            </div>

            {/* Contact Info */}
            <div className="mt-12 bg-gradient-to-br from-slate-900 to-slate-950 border border-slate-800 rounded-xl p-8">
                <h2 className="text-xl font-bold text-white mb-6">
                    {lang === "en" ? "Data Controller Contact" : "Contacto del Responsable del Tratamiento"}
                </h2>
                <div className="space-y-4 text-slate-400">
                    <p className="font-semibold text-white">Adam Feldmann PhD</p>
                    <div className="flex items-start space-x-3">
                        <MapPin className="w-5 h-5 text-primary mt-0.5 flex-shrink-0" />
                        <span>9 Calle Lia Tavio, Puerto de la Cruz<br />38400, Santa Cruz de Tenerife<br />Islas Canarias, España</span>
                    </div>
                    <div className="flex items-center space-x-3">
                        <Phone className="w-5 h-5 text-primary flex-shrink-0" />
                        <span>+34 603 228 660</span>
                    </div>
                    <div className="flex items-center space-x-3">
                        <Mail className="w-5 h-5 text-primary flex-shrink-0" />
                        <a href="mailto:info@theainewshub.com" className="hover:text-primary transition-colors">
                            info@theainewshub.com
                        </a>
                    </div>
                    <div className="flex items-center space-x-3">
                        <Globe className="w-5 h-5 text-primary flex-shrink-0" />
                        <span>NIF: ESZ0599925K</span>
                    </div>
                </div>
            </div>
        </div>
    );
}
