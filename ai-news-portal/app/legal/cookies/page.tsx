"use client";

import { useState } from "react";
import { Cookie, Mail, MapPin, Phone, Globe } from "lucide-react";

export default function CookiePolicyPage() {
    const [lang, setLang] = useState<"en" | "es">("en");

    const content = {
        en: {
            title: "Cookie Policy",
            lastUpdated: "Last updated: December 2024",
            intro: "This Cookie Policy explains what cookies are, how The AI News Hub uses them, and your choices regarding cookies.",
            sections: [
                {
                    title: "1. What Are Cookies?",
                    content: "Cookies are small text files stored on your device when you visit a website. They help the website remember your preferences and understand how you interact with the site."
                },
                {
                    title: "2. Types of Cookies We Use",
                    content: `**Essential Cookies**
These are necessary for the website to function properly. They enable basic features like page navigation and access to secure areas. The website cannot function properly without these cookies.

**Analytics Cookies**
We use analytics cookies to understand how visitors interact with our website. This helps us improve our services. These cookies collect information anonymously.

**Preference Cookies**
These cookies remember your preferences (like language settings and theme) to provide you with a personalized experience.

**Marketing Cookies**
We do not currently use marketing or advertising cookies.`
                },
                {
                    title: "3. Cookies We Use",
                    content: `| Cookie Name | Purpose | Duration |
|-------------|---------|----------|
| consent | Stores your cookie consent preference | 1 year |
| theme | Remembers your dark/light mode preference | 1 year |
| session | Essential for authentication | Session |
| _ga, _gid | Google Analytics tracking | 2 years |`
                },
                {
                    title: "4. Third-Party Cookies",
                    content: `We may use third-party services that set their own cookies:

• **Google Analytics**: Used to analyze website traffic and user behavior
• **Stripe**: Used for processing payments (if applicable)

These third parties have their own privacy and cookie policies.`
                },
                {
                    title: "5. Managing Cookies",
                    content: `You can control cookies through:

**Browser Settings**: Most browsers allow you to block or delete cookies. Check your browser's help section for instructions.

**Cookie Consent Banner**: When you first visit our site, you can choose which cookies to accept.

**Opt-Out Links**:
• Google Analytics: https://tools.google.com/dlpage/gaoptout

Please note that blocking some cookies may affect the functionality of our website.`
                },
                {
                    title: "6. Your Rights",
                    content: "Under GDPR and Spanish data protection law, you have the right to access, correct, or delete your personal data, including data collected through cookies. Contact us at info@theainewshub.com to exercise these rights."
                },
                {
                    title: "7. Changes to This Policy",
                    content: "We may update this Cookie Policy from time to time. Changes will be posted on this page with an updated revision date."
                }
            ]
        },
        es: {
            title: "Política de Cookies",
            lastUpdated: "Última actualización: Diciembre 2024",
            intro: "Esta Política de Cookies explica qué son las cookies, cómo The AI News Hub las utiliza, y sus opciones con respecto a las cookies.",
            sections: [
                {
                    title: "1. ¿Qué Son las Cookies?",
                    content: "Las cookies son pequeños archivos de texto almacenados en su dispositivo cuando visita un sitio web. Ayudan al sitio web a recordar sus preferencias y a entender cómo interactúa con el sitio."
                },
                {
                    title: "2. Tipos de Cookies que Utilizamos",
                    content: `**Cookies Esenciales**
Son necesarias para que el sitio web funcione correctamente. Permiten funciones básicas como la navegación por páginas y el acceso a áreas seguras. El sitio web no puede funcionar correctamente sin estas cookies.

**Cookies de Análisis**
Utilizamos cookies de análisis para entender cómo los visitantes interactúan con nuestro sitio web. Esto nos ayuda a mejorar nuestros servicios. Estas cookies recopilan información de forma anónima.

**Cookies de Preferencias**
Estas cookies recuerdan sus preferencias (como idioma y tema) para proporcionarle una experiencia personalizada.

**Cookies de Marketing**
Actualmente no utilizamos cookies de marketing o publicidad.`
                },
                {
                    title: "3. Cookies que Utilizamos",
                    content: `| Nombre de Cookie | Propósito | Duración |
|------------------|-----------|----------|
| consent | Almacena su preferencia de consentimiento de cookies | 1 año |
| theme | Recuerda su preferencia de modo oscuro/claro | 1 año |
| session | Esencial para la autenticación | Sesión |
| _ga, _gid | Seguimiento de Google Analytics | 2 años |`
                },
                {
                    title: "4. Cookies de Terceros",
                    content: `Podemos utilizar servicios de terceros que establecen sus propias cookies:

• **Google Analytics**: Utilizado para analizar el tráfico del sitio web y el comportamiento de los usuarios
• **Stripe**: Utilizado para procesar pagos (si aplica)

Estos terceros tienen sus propias políticas de privacidad y cookies.`
                },
                {
                    title: "5. Gestión de Cookies",
                    content: `Puede controlar las cookies a través de:

**Configuración del Navegador**: La mayoría de los navegadores permiten bloquear o eliminar cookies. Consulte la sección de ayuda de su navegador para obtener instrucciones.

**Banner de Consentimiento de Cookies**: Cuando visite nuestro sitio por primera vez, puede elegir qué cookies aceptar.

**Enlaces de Exclusión**:
• Google Analytics: https://tools.google.com/dlpage/gaoptout

Tenga en cuenta que bloquear algunas cookies puede afectar la funcionalidad de nuestro sitio web.`
                },
                {
                    title: "6. Sus Derechos",
                    content: "Bajo el RGPD y la ley española de protección de datos, tiene derecho a acceder, corregir o eliminar sus datos personales, incluidos los datos recopilados a través de cookies. Contáctenos en info@theainewshub.com para ejercer estos derechos."
                },
                {
                    title: "7. Cambios en Esta Política",
                    content: "Podemos actualizar esta Política de Cookies de vez en cuando. Los cambios se publicarán en esta página con una fecha de revisión actualizada."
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
                    <Cookie className="w-8 h-8 text-primary" />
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
                    {lang === "en" ? "Contact Us" : "Contáctenos"}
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
