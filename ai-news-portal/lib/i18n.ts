// Multi-language support for AI News Portal
// Supports 24 EU languages + Wolof + Cape Verdean Creole

export type LanguageCode =
    | 'en' | 'es' | 'de' | 'fr' | 'it' | 'pt' | 'nl' | 'pl' | 'cs' | 'sk'
    | 'hu' | 'ro' | 'bg' | 'hr' | 'sl' | 'et' | 'lv' | 'lt' | 'mt' | 'ga'
    | 'el' | 'fi' | 'sv' | 'da' | 'wo' | 'kea'; // wo = Wolof, kea = Cape Verdean Creole

export const languageNames: Record<LanguageCode, string> = {
    en: 'English',
    es: 'Español',
    de: 'Deutsch',
    fr: 'Français',
    it: 'Italiano',
    pt: 'Português',
    nl: 'Nederlands',
    pl: 'Polski',
    cs: 'Čeština',
    sk: 'Slovenčina',
    hu: 'Magyar',
    ro: 'Română',
    bg: 'Български',
    hr: 'Hrvatski',
    sl: 'Slovenščina',
    et: 'Eesti',
    lv: 'Latviešu',
    lt: 'Lietuvių',
    mt: 'Malti',
    ga: 'Gaeilge',
    el: 'Ελληνικά',
    fi: 'Suomi',
    sv: 'Svenska',
    da: 'Dansk',
    wo: 'Wolof',
    kea: 'Kriolu'
};

type TranslationKey =
    | 'appName'
    | 'dashboard'
    | 'editorial'
    | 'insights'
    | 'research'
    | 'business'
    | 'science'
    | 'coding'
    | 'archive'
    | 'calendar'
    | 'admin'
    | 'settings'
    | 'search'
    | 'searchPlaceholder'
    | 'trending'
    | 'featuredArticle'
    | 'readMore'
    | 'minutes'
    | 'hours'
    | 'days'
    | 'ago'
    | 'justNow'
    | 'breakingNews'
    | 'loading'
    | 'noResults'
    | 'searchResults'
    | 'categories'
    | 'allCategories'
    | 'filterBy'
    | 'sortBy'
    | 'latest'
    | 'oldest'
    | 'mostViewed'
    | 'comments'
    | 'share'
    | 'save'
    | 'saved'
    | 'darkMode'
    | 'lightMode'
    | 'language'
    | 'profile'
    | 'logout'
    | 'login';

export type Translations = Record<TranslationKey, string>;

export const translations: Record<LanguageCode, Translations> = {
    en: {
        appName: 'AI NEXUS',
        dashboard: 'Dashboard',
        editorial: 'Editorial',
        insights: 'Insights',
        research: 'Research',
        business: 'Business',
        science: 'Science',
        coding: 'Coding',
        archive: 'Archive',
        calendar: 'Calendar',
        admin: 'Admin',
        settings: 'Settings',
        search: 'Search',
        searchPlaceholder: 'Search news, articles...',
        trending: 'Trending Now',
        featuredArticle: 'Featured Article',
        readMore: 'Read More',
        minutes: 'minutes',
        hours: 'hours',
        days: 'days',
        ago: 'ago',
        justNow: 'Just now',
        breakingNews: 'Breaking News',
        loading: 'Loading...',
        noResults: 'No results found',
        searchResults: 'Search Results',
        categories: 'Categories',
        allCategories: 'All Categories',
        filterBy: 'Filter by',
        sortBy: 'Sort by',
        latest: 'Latest',
        oldest: 'Oldest',
        mostViewed: 'Most Viewed',
        comments: 'Comments',
        share: 'Share',
        save: 'Save',
        saved: 'Saved',
        darkMode: 'Dark Mode',
        lightMode: 'Light Mode',
        language: 'Language',
        profile: 'Profile',
        logout: 'Logout',
        login: 'Login'
    },
    es: {
        appName: 'AI NEXUS',
        dashboard: 'Panel',
        editorial: 'Editorial',
        insights: 'Perspectivas',
        research: 'Investigación',
        business: 'Negocios',
        science: 'Ciencia',
        coding: 'Programación',
        archive: 'Archivo',
        calendar: 'Calendario',
        admin: 'Administración',
        settings: 'Configuración',
        search: 'Buscar',
        searchPlaceholder: 'Buscar noticias, artículos...',
        trending: 'Tendencias',
        featuredArticle: 'Artículo Destacado',
        readMore: 'Leer Más',
        minutes: 'minutos',
        hours: 'horas',
        days: 'días',
        ago: 'hace',
        justNow: 'Ahora mismo',
        breakingNews: 'Última Hora',
        loading: 'Cargando...',
        noResults: 'No se encontraron resultados',
        searchResults: 'Resultados de Búsqueda',
        categories: 'Categorías',
        allCategories: 'Todas las Categorías',
        filterBy: 'Filtrar por',
        sortBy: 'Ordenar por',
        latest: 'Más Recientes',
        oldest: 'Más Antiguos',
        mostViewed: 'Más Vistos',
        comments: 'Comentarios',
        share: 'Compartir',
        save: 'Guardar',
        saved: 'Guardado',
        darkMode: 'Modo Oscuro',
        lightMode: 'Modo Claro',
        language: 'Idioma',
        profile: 'Perfil',
        logout: 'Cerrar Sesión',
        login: 'Iniciar Sesión'
    },
    wo: {
        // Wolof translations with proper orthography
        appName: 'AI NEXUS',
        dashboard: 'Bëgg-bëgg',
        editorial: 'Wax yu njëkk',
        insights: 'Xalaas',
        research: 'Cërëb',
        business: 'Alal',
        science: 'Xam-xam',
        coding: 'Kododaa',
        archive: 'Denc yi',
        calendar: 'Bés',
        admin: 'Boroom',
        settings: 'Teral',
        search: 'Seet',
        searchPlaceholder: 'Seet xibaar yi, bind yi...',
        trending: 'Yu bees lool',
        featuredArticle: 'Bind bu njëkk',
        readMore: 'Jàng ci kanam',
        minutes: 'simili',
        hours: 'waxtu',
        days: 'fan',
        ago: 'ci ginnaaw',
        justNow: 'Leegi',
        breakingNews: 'Xibaar bu bees',
        loading: 'Dañu ngi yëgle...',
        noResults: 'Amul lu fecc',
        searchResults: 'Li ñu seet',
        categories: 'Wàllu',
        allCategories: 'Wàllu yépp',
        filterBy: 'Tëral ak',
        sortBy: 'Reer ak',
        latest: 'Yu bees',
        oldest: 'Yu yàgg',
        mostViewed: 'Yu ñu gëna xool',
        comments: 'Làkk',
        share: 'Seññ',
        save: 'Denc',
        saved: 'Denc na',
        darkMode: 'Dund bu ñuul',
        lightMode: 'Dund bu weex',
        language: 'Làkk',
        profile: 'Sa yoon',
        logout: 'Génn',
        login: 'Dugg'
    },
    // Placeholder EU languages use English as base (in production, these would be fully translated)
    de: {} as Translations,
    fr: {} as Translations,
    it: {} as Translations,
    pt: {} as Translations,
    nl: {} as Translations,
    pl: {} as Translations,
    cs: {} as Translations,
    sk: {} as Translations,
    hu: {} as Translations,
    ro: {} as Translations,
    bg: {} as Translations,
    hr: {} as Translations,
    sl: {} as Translations,
    et: {} as Translations,
    lv: {} as Translations,
    lt: {} as Translations,
    mt: {} as Translations,
    ga: {} as Translations,
    el: {} as Translations,
    fi: {} as Translations,
    sv: {} as Translations,
    da: {} as Translations,
    kea: {} as Translations
};

// Fill placeholder languages with English translations
const placeholderLanguages: LanguageCode[] = [
    'de', 'fr', 'it', 'pt', 'nl', 'pl', 'cs', 'sk', 'hu', 'ro', 'bg', 'hr',
    'sl', 'et', 'lv', 'lt', 'mt', 'ga', 'el', 'fi', 'sv', 'da', 'kea'
];

placeholderLanguages.forEach(lang => {
    translations[lang] = { ...translations.en };
});
