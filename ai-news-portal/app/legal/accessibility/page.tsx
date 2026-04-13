"use client";

import { useState } from "react";
import { Accessibility, Mail, CheckCircle } from "lucide-react";

export default function AccessibilityPage() {
    const [lang, setLang] = useState<"en" | "es">("en");

    const content = {
        en: {
            title: "Accessibility Statement",
            lastUpdated: "Last updated: December 2024",
            intro: "The AI News Hub is committed to ensuring digital accessibility for people with disabilities. We are continually improving the user experience for everyone and applying the relevant accessibility standards.",
            sections: [
                {
                    title: "Accessibility Standards",
                    content: `We aim to conform to the Web Content Accessibility Guidelines (WCAG) 2.1 Level AA. These guidelines explain how to make web content more accessible for people with disabilities.

Our website is designed to be compatible with:
• Screen readers and other assistive technologies
• Keyboard-only navigation
• Various display modes and text sizes`
                },
                {
                    title: "Accessibility Features",
                    content: `Our website includes the following accessibility features:

• **Semantic HTML**: Proper heading structure and landmarks for screen reader navigation
• **Color Contrast**: Text and interactive elements meet WCAG AA contrast requirements
• **Keyboard Navigation**: All interactive elements are accessible via keyboard
• **Focus Indicators**: Visible focus states for keyboard users
• **Alt Text**: Images include descriptive alternative text
• **Responsive Design**: Content adapts to different screen sizes and zoom levels
• **Skip Links**: Skip navigation links for screen reader users
• **ARIA Labels**: Where needed for enhanced screen reader compatibility`
                },
                {
                    title: "Known Limitations",
                    content: `While we strive for full accessibility, some limitations may exist:

• **Dynamic Content**: Some AI-generated content may have inconsistent accessibility
• **Third-Party Content**: External embeds or widgets may have their own accessibility limitations
• **Legacy Content**: Older articles may not meet current accessibility standards

We are actively working to address these limitations.`
                },
                {
                    title: "Feedback",
                    content: `We welcome your feedback on the accessibility of The AI News Hub. Please let us know if you encounter accessibility barriers:

**Email**: info@theainewshub.com
**Subject**: Accessibility Feedback

When contacting us, please include:
• A description of the accessibility problem
• The web page address (URL) where you encountered the issue
• Your assistive technology (if applicable)

We will try to respond to feedback within 5 business days.`
                },
                {
                    title: "Compatibility",
                    content: `This website is designed to be compatible with:

**Browsers**: Chrome, Firefox, Safari, Edge (latest versions)
**Screen Readers**: NVDA, JAWS, VoiceOver, TalkBack
**Operating Systems**: Windows, macOS, iOS, Android`
                }
            ],
            commitment: "Our Commitment",
            commitmentText: "We are committed to ensuring that The AI News Hub is accessible to the widest possible audience, regardless of ability. Accessibility is an ongoing effort, and we will continue to update our website to meet or exceed accessibility standards."
        },
        es: {
            title: "Declaración de Accesibilidad",
            lastUpdated: "Última actualización: Diciembre 2024",
            intro: "The AI News Hub está comprometido con garantizar la accesibilidad digital para personas con discapacidades. Mejoramos continuamente la experiencia del usuario para todos y aplicamos los estándares de accesibilidad relevantes.",
            sections: [
                {
                    title: "Estándares de Accesibilidad",
                    content: `Aspiramos a cumplir con las Pautas de Accesibilidad para el Contenido Web (WCAG) 2.1 Nivel AA. Estas pautas explican cómo hacer el contenido web más accesible para personas con discapacidades.

Nuestro sitio web está diseñado para ser compatible con:
• Lectores de pantalla y otras tecnologías de asistencia
• Navegación solo con teclado
• Varios modos de visualización y tamaños de texto`
                },
                {
                    title: "Características de Accesibilidad",
                    content: `Nuestro sitio web incluye las siguientes características de accesibilidad:

• **HTML Semántico**: Estructura de encabezados y puntos de referencia para navegación con lector de pantalla
• **Contraste de Color**: El texto y los elementos interactivos cumplen con los requisitos de contraste WCAG AA
• **Navegación por Teclado**: Todos los elementos interactivos son accesibles mediante teclado
• **Indicadores de Foco**: Estados de foco visibles para usuarios de teclado
• **Texto Alternativo**: Las imágenes incluyen texto alternativo descriptivo
• **Diseño Responsivo**: El contenido se adapta a diferentes tamaños de pantalla y niveles de zoom
• **Enlaces de Salto**: Enlaces para saltar la navegación para usuarios de lectores de pantalla
• **Etiquetas ARIA**: Donde sea necesario para mayor compatibilidad con lectores de pantalla`
                },
                {
                    title: "Limitaciones Conocidas",
                    content: `Aunque nos esforzamos por una accesibilidad completa, pueden existir algunas limitaciones:

• **Contenido Dinámico**: Algunos contenidos generados por IA pueden tener accesibilidad inconsistente
• **Contenido de Terceros**: Los embeds externos o widgets pueden tener sus propias limitaciones de accesibilidad
• **Contenido Antiguo**: Los artículos más antiguos pueden no cumplir con los estándares de accesibilidad actuales

Estamos trabajando activamente para abordar estas limitaciones.`
                },
                {
                    title: "Comentarios",
                    content: `Agradecemos sus comentarios sobre la accesibilidad de The AI News Hub. Por favor, háganos saber si encuentra barreras de accesibilidad:

**Email**: info@theainewshub.com
**Asunto**: Comentarios sobre Accesibilidad

Al contactarnos, por favor incluya:
• Una descripción del problema de accesibilidad
• La dirección de la página web (URL) donde encontró el problema
• Su tecnología de asistencia (si aplica)

Intentaremos responder a los comentarios dentro de 5 días hábiles.`
                },
                {
                    title: "Compatibilidad",
                    content: `Este sitio web está diseñado para ser compatible con:

**Navegadores**: Chrome, Firefox, Safari, Edge (últimas versiones)
**Lectores de Pantalla**: NVDA, JAWS, VoiceOver, TalkBack
**Sistemas Operativos**: Windows, macOS, iOS, Android`
                }
            ],
            commitment: "Nuestro Compromiso",
            commitmentText: "Estamos comprometidos a garantizar que The AI News Hub sea accesible para la audiencia más amplia posible, independientemente de su capacidad. La accesibilidad es un esfuerzo continuo, y continuaremos actualizando nuestro sitio web para cumplir o superar los estándares de accesibilidad."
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
                    <Accessibility className="w-8 h-8 text-primary" />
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

            {/* Commitment */}
            <div className="mt-12 bg-gradient-to-br from-green-500/10 to-transparent border border-green-500/30 rounded-xl p-8">
                <div className="flex items-center justify-center space-x-2 mb-4">
                    <CheckCircle className="w-6 h-6 text-green-400" />
                    <h2 className="text-2xl font-bold text-white">{t.commitment}</h2>
                </div>
                <p className="text-slate-300 text-center max-w-2xl mx-auto">
                    {t.commitmentText}
                </p>
            </div>
        </div>
    );
}
