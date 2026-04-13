"use client";

import { useState } from "react";
import { Scale, Mail, MapPin, Phone, Globe } from "lucide-react";

export default function GDPRPage() {
    const [lang, setLang] = useState<"en" | "es">("en");

    const content = {
        en: {
            title: "GDPR Compliance",
            lastUpdated: "Last updated: December 2024",
            intro: "The AI News Hub is committed to protecting your privacy and complying with the General Data Protection Regulation (GDPR) and Spain's Organic Law on Data Protection (LOPDGDD).",
            sections: [
                {
                    title: "Data Controller",
                    content: `**Adam Feldmann PhD**
9 Calle Lia Tavio, Puerto de la Cruz
38400, Santa Cruz de Tenerife
Islas Canarias, España

Email: info@theainewshub.com
Phone: +34 603 228 660
NIF: ESZ0599925K

The Canary Islands operate under the IGIC tax regime (not mainland Spain's IVA). As a registered autónomo (self-employed professional), this business is exempt from IGIC.`
                },
                {
                    title: "Your Rights Under GDPR",
                    content: `As a data subject, you have the following rights:

**Right of Access (Article 15)**
You can request a copy of all personal data we hold about you.

**Right to Rectification (Article 16)**
You can request correction of inaccurate personal data.

**Right to Erasure (Article 17)**
You can request deletion of your personal data ("right to be forgotten").

**Right to Restriction (Article 18)**
You can request that we limit the processing of your data.

**Right to Data Portability (Article 20)**
You can request your data in a structured, machine-readable format.

**Right to Object (Article 21)**
You can object to processing based on legitimate interests.

**Right to Withdraw Consent (Article 7)**
You can withdraw consent at any time where processing is based on consent.`
                },
                {
                    title: "How to Exercise Your Rights",
                    content: `To exercise any of these rights, please contact us at:

Email: info@theainewshub.com
Subject: "GDPR Request - [Your Right]"

We will respond to your request within 30 days. If your request is complex, we may extend this period by an additional 60 days, and we will inform you of such extension.

You may also lodge a complaint with the Spanish Data Protection Agency (AEPD):
Agencia Española de Protección de Datos
C/ Jorge Juan, 6
28001 Madrid
www.aepd.es`
                },
                {
                    title: "Legal Basis for Processing",
                    content: `We process personal data under the following legal bases:

• **Consent** - For newsletter subscriptions and optional features
• **Legitimate Interest** - For analytics and website improvement
• **Contract Performance** - For providing our services to registered users
• **Legal Obligation** - For compliance with applicable laws`
                },
                {
                    title: "Data Retention",
                    content: `We retain personal data as follows:

• **Newsletter subscriptions**: Until you unsubscribe
• **Account data**: Until you request deletion
• **Analytics data**: Anonymized after 26 months
• **Server logs**: 90 days

After these periods, data is securely deleted or anonymized.`
                },
                {
                    title: "International Transfers",
                    content: `Some of our service providers may process data outside the EU/EEA. When this occurs, we ensure appropriate safeguards are in place, including:

• Standard Contractual Clauses (SCCs)
• Adequacy decisions by the European Commission
• Binding Corporate Rules where applicable`
                }
            ]
        },
        es: {
            title: "Cumplimiento del RGPD",
            lastUpdated: "Última actualización: Diciembre 2024",
            intro: "The AI News Hub está comprometido con la protección de su privacidad y el cumplimiento del Reglamento General de Protección de Datos (RGPD) y la Ley Orgánica de Protección de Datos de España (LOPDGDD).",
            sections: [
                {
                    title: "Responsable del Tratamiento",
                    content: `**Adam Feldmann PhD**
9 Calle Lia Tavio, Puerto de la Cruz
38400, Santa Cruz de Tenerife
Islas Canarias, España

Email: info@theainewshub.com
Teléfono: +34 603 228 660
NIF: ESZ0599925K

Las Islas Canarias operan bajo el régimen fiscal del IGIC (no el IVA de la España peninsular). Como autónomo registrado, este negocio está exento de IGIC.`
                },
                {
                    title: "Sus Derechos Bajo el RGPD",
                    content: `Como interesado, tiene los siguientes derechos:

**Derecho de Acceso (Artículo 15)**
Puede solicitar una copia de todos los datos personales que tenemos sobre usted.

**Derecho de Rectificación (Artículo 16)**
Puede solicitar la corrección de datos personales inexactos.

**Derecho de Supresión (Artículo 17)**
Puede solicitar la eliminación de sus datos personales ("derecho al olvido").

**Derecho de Limitación (Artículo 18)**
Puede solicitar que limitemos el tratamiento de sus datos.

**Derecho a la Portabilidad (Artículo 20)**
Puede solicitar sus datos en un formato estructurado y legible por máquina.

**Derecho de Oposición (Artículo 21)**
Puede oponerse al tratamiento basado en intereses legítimos.

**Derecho a Retirar el Consentimiento (Artículo 7)**
Puede retirar el consentimiento en cualquier momento cuando el tratamiento se base en el consentimiento.`
                },
                {
                    title: "Cómo Ejercer Sus Derechos",
                    content: `Para ejercer cualquiera de estos derechos, contáctenos en:

Email: info@theainewshub.com
Asunto: "Solicitud RGPD - [Su Derecho]"

Responderemos a su solicitud en un plazo de 30 días. Si su solicitud es compleja, podemos extender este período por 60 días adicionales, y le informaremos de dicha extensión.

También puede presentar una reclamación ante la Agencia Española de Protección de Datos (AEPD):
Agencia Española de Protección de Datos
C/ Jorge Juan, 6
28001 Madrid
www.aepd.es`
                },
                {
                    title: "Base Legal para el Tratamiento",
                    content: `Tratamos datos personales bajo las siguientes bases legales:

• **Consentimiento** - Para suscripciones al boletín y funciones opcionales
• **Interés Legítimo** - Para análisis y mejora del sitio web
• **Ejecución de Contrato** - Para proporcionar nuestros servicios a usuarios registrados
• **Obligación Legal** - Para el cumplimiento de las leyes aplicables`
                },
                {
                    title: "Conservación de Datos",
                    content: `Conservamos los datos personales de la siguiente manera:

• **Suscripciones al boletín**: Hasta que se dé de baja
• **Datos de cuenta**: Hasta que solicite la eliminación
• **Datos de análisis**: Anonimizados después de 26 meses
• **Registros del servidor**: 90 días

Después de estos períodos, los datos se eliminan de forma segura o se anonimizan.`
                },
                {
                    title: "Transferencias Internacionales",
                    content: `Algunos de nuestros proveedores de servicios pueden procesar datos fuera de la UE/EEE. Cuando esto ocurre, nos aseguramos de que existan las salvaguardas apropiadas, incluyendo:

• Cláusulas Contractuales Tipo (CCT)
• Decisiones de adecuación de la Comisión Europea
• Normas Corporativas Vinculantes donde sea aplicable`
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
                    <Scale className="w-8 h-8 text-primary" />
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
        </div>
    );
}
