# Project Template: React Native + TypeScript

**Stack:** React Native 0.74+, TypeScript 5+, Expo 50+, NativeWind
**Category:** Mobile App

---

## QUICK START

```bash
# Clone template
git clone https://github.com/org/rn-ts-template my-app
cd my-app

# Install dependencies
pnpm install

# Start development
pnpm dev
# or: npx expo start
```

---

## TECHNOLOGY STACK

| Category | Technology | Version |
|----------|------------|---------|
| Framework | React Native | 0.74+ |
| Language | TypeScript | 5.x |
| Framework | Expo | 50+ |
| Styling | NativeWind / Tailwind | 4.x |
| Navigation | Expo Router | 3.x |
| State | Zustand / Jotai | Latest |
| Testing | Jest + React Native Testing Library | Latest |
| Package Manager | pnpm | 9.x |
| Linting | ESLint | 9.x |
| Formatting | Prettier | 3.x |

---

## PROJECT STRUCTURE

```
rn-ts-template/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── release.yml
├── .husky/
│   ├── pre-commit
│   └── commit-msg
├── .vscode/
│   ├── settings.json
│   └── extensions.json
├── app/
│   ├── (auth)/
│   │   ├── _layout.tsx
│   │   ├── login.tsx
│   │   └── register.tsx
│   ├── (tabs)/
│   │   ├── _layout.tsx
│   │   ├── index.tsx
│   │   ├── explore.tsx
│   │   └── settings.tsx
│   ├── _layout.tsx
│   ├── +not-found.tsx
│   └── +html.tsx
├── components/
│   ├── ui/
│   ├── forms/
│   └── layout/
├── hooks/
├── lib/
│   ├── api.ts
│   ├── auth.ts
│   ├── storage.ts
│   └── utils.ts
├── constants/
│   ├── colors.ts
│   └── layout.ts
├── types/
├── styles/
├── assets/
│   ├── fonts/
│   └── images/
├── app.json
├── eas.json
├── eas-build.json
├── .editorconfig
├── .gitignore
├── .prettierrc
├── .eslintrc.js
├── commitlint.config.js
├── lintstagedrc
├── package.json
├── pnpm-lock.yaml
├── tsconfig.json
├── tailwind.config.ts
├── metro.config.js
├── babel.config.js
├── jest.config.js
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CHANGELOG.md
└── .env.example
```

---

## KEY CONFIGURATIONS

### Expo Config
```json
// app.json
{
  "expo": {
    "name": "MyApp",
    "slug": "my-app",
    "version": "1.0.0",
    "orientation": "portrait",
    "icon": "./assets/icon.png",
    "userInterfaceStyle": "automatic",
    "splash": {
      "image": "./assets/splash.png",
      "resizeMode": "contain",
      "backgroundColor": "#ffffff"
    },
    "assetBundlePatterns": ["**/*"],
    "ios": {
      "supportsTablet": true,
      "bundleIdentifier": "com.company.myapp",
      "infoPlist": {
        "NSAppTransportSecurity": {
          "NSAllowsArbitraryLoads": true
        }
      }
    },
    "android": {
      "adaptiveIcon": {
        "foregroundImage": "./assets/adaptive-icon.png",
        "backgroundColor": "#ffffff"
      },
      "package": "com.company.myapp"
    },
    "web": {
      "favicon": "./assets/favicon.png"
    },
    "plugins": [
      "expo-router",
      "expo-font",
      ["expo-notifications", { "icon": "./assets/notification-icon.png" }],
      ["expo-build-properties", { "ios": { "useFrameworks": "static" } }]
    ],
    "experiments": {
      "typedRoutes": true
    }
  }
}
```

### TypeScript Config
```json
// tsconfig.json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noPropertyAccessFromIndexSignature": true,
    "forceConsistentCasingInFileNames": true,
    "skipLibCheck": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "target": "ES2022",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "verbatimModuleSyntax": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["./*"],
      "@components/*": ["./components/*"],
      "@hooks/*": ["./hooks/*"],
      "@lib/*": ["./lib/*"],
      "@constants/*": ["./constants/*"],
      "@types/*": ["./types/*"]
    }
  },
  "include": ["**/*.ts", "**/*.tsx", ".expo/types/**/*.ts", "expo-env.d.ts"],
  "exclude": ["node_modules", "dist", ".expo"]
}
```

### Tailwind/NativeWind Config
```typescript
// tailwind.config.ts
import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './app/**/*.{js,ts,jsx,tsx}',
    './components/**/*.{js,ts,jsx,tsx}',
    './hooks/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eff6ff',
          500: '#3b82f6',
          600: '#2563eb',
          900: '#1e3a8a',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
  corePlugins: {
    preflight: false,
  },
};

export default config;
```

### NativeWind Setup
```typescript
// global.css
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --color-primary: 59 130 246;
    --color-primary-foreground: 255 255 255;
  }
}

@layer utilities {
  .safe-top {
    padding-top: env(safe-area-inset-top);
  }
  .safe-bottom {
    padding-bottom: env(safe-area-inset-bottom);
  }
}
```

### Metro Config
```javascript
// metro.config.js
const { getDefaultConfig } = require('expo/metro-config');
const { withNativeWind } = require('nativewind/metro');

const config = getDefaultConfig(__dirname);

config.transformer.babelTransformerPath = require.resolve('react-native-svg-transformer');
config.resolver.assetExts = config.resolver.assetExts.filter(ext => ext !== 'svg');
config.resolver.sourceExts = [...config.resolver.sourceExts, 'svg'];

module.exports = withNativeWind(config, { input: './global.css' });
```

---

## KEY FEATURES

### Authentication
```typescript
// lib/auth.ts
import { createClient } from '@supabase/supabase-js';
import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import * as SecureStore from 'expo-secure-store';

interface AuthState {
  user: User | null;
  session: Session | null;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      session: null,
      signIn: async (email, password) => {
        const { data, error } = await supabase.auth.signInWithPassword({ email, password });
        if (error) throw error;
        set({ user: data.user, session: data.session });
      },
      signUp: async (email, password) => {
        const { data, error } = await supabase.auth.signUp({ email, password });
        if (error) throw error;
        set({ user: data.user, session: data.session });
      },
      signOut: async () => {
        await supabase.auth.signOut();
        set({ user: null, session: null });
      },
    }),
    {
      name: 'auth-storage',
      storage: createJSONStorage(() => SecureStore),
    }
  )
);
```

### API Client
```typescript
// lib/api.ts
import { createClient } from '@supabase/supabase-js';
import * as SecureStore from 'expo-secure-store';

const supabaseUrl = process.env.EXPO_PUBLIC_SUPABASE_URL!;
const supabaseAnonKey = process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY!;

export const supabase = createClient(supabaseUrl, supabaseAnonKey, {
  auth: {
    storage: {
      getItem: (key) => SecureStore.getItemAsync(key),
      setItem: (key, value) => SecureStore.setItemAsync(key, value),
      removeItem: (key) => SecureStore.deleteItemAsync(key),
    },
    autoRefreshToken: true,
    persistSession: true,
    detectSessionInUrl: false,
  },
});

// API wrapper with error handling
export async function apiRequest<T>(
  fn: () => Promise<{ data: T | null; error: any }>
): Promise<T> {
  const { data, error } = await fn();
  if (error) throw new Error(error.message);
  return data!;
}
```

### Navigation (Expo Router)
```tsx
// app/(tabs)/_layout.tsx
import { Tabs } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';

export default function TabLayout() {
  return (
    <Tabs screenOptions={{ headerShown: false }}>
      <Tabs.Screen
        name="index"
        options={{
          title: 'Home',
          tabBarIcon: ({ focused, color }) => (
            <Ionicons name={focused ? 'home' : 'home-outline'} size={24} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="explore"
        options={{
          title: 'Explore',
          tabBarIcon: ({ focused, color }) => (
            <Ionicons name={focused ? 'compass' : 'compass-outline'} size={24} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="settings"
        options={{
          title: 'Settings',
          tabBarIcon: ({ focused, color }) => (
            <Ionicons name={focused ? 'settings' : 'settings-outline'} size={24} color={color} />
          ),
        }}
      />
    </Tabs>
  );
}
```

### UI Components
```tsx
// components/ui/Button.tsx
import { Pressable, Text, View } from 'react-native';
import { tw } from 'nativewind';

interface ButtonProps extends PressableProps {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
  children: React.ReactNode;
  icon?: React.ReactNode;
}

export function Button({
  variant = 'primary',
  size = 'md',
  loading = false,
  children,
  icon,
  disabled,
  ...props
}: ButtonProps) {
  const baseStyles = 'inline-flex items-center justify-center rounded-lg font-medium transition-colors';
  const variants = {
    primary: 'bg-primary-600 text-white active:bg-primary-700',
    secondary: 'bg-gray-100 text-gray-900 active:bg-gray-200 dark:bg-gray-800 dark:text-gray-100',
    outline: 'border-2 border-primary-600 text-primary-600 active:bg-primary-50',
    ghost: 'text-primary-600 active:bg-primary-50',
  };
  const sizes = {
    sm: 'px-3 py-1.5 text-sm gap-1.5',
    md: 'px-4 py-2 text-base gap-2',
    lg: 'px-6 py-3 text-lg gap-2.5',
  };

  return (
    <Pressable
      disabled={disabled || loading}
      style={[
        tw`${baseStyles} ${variants[variant]} ${sizes[size]}`,
        disabled && tw`opacity-50`,
      ]}
      {...props}
    >
      {loading && <ActivityIndicator size="small" color="white" />}
      {!loading && icon && <View>{icon}</View>}
      <Text style={tw`font-medium`}>{children}</Text>
    </Pressable>
  );
}
```

---

## DEVELOPMENT COMMANDS

```bash
# Development
pnpm dev              # Start Expo dev server
pnpm dev:ios          # Start iOS simulator
pnpm dev:android      # Start Android emulator
pnpm dev:web          # Start web version

# Code Quality
pnpm lint             # Run ESLint
pnpm lint:fix         # Fix ESLint errors
pnpm format           # Format with Prettier
pnpm typecheck        # TypeScript check

# Testing
pnpm test             # Run unit tests
pnpm test:watch       # Watch mode
pnpm test:coverage    # Coverage report

# Building
pnpm build:ios        # Build iOS
pnpm build:android    # Build Android
pnpm build:web        # Build for web

# EAS Build
pnpm eas:build:ios    # Build iOS with EAS
pnpm eas:build:android # Build Android with EAS
pnpm eas:submit:ios   # Submit to App Store
pnpm eas:submit:android # Submit to Play Store
```

---

## ENVIRONMENT VARIABLES

```bash
# .env.example
EXPO_PUBLIC_API_URL=https://api.example.com
EXPO_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
EXPO_PUBLIC_SUPABASE_ANON_KEY=your-anon-key

# Feature Flags
EXPO_PUBLIC_ENABLE_BETA=false
EXPO_PUBLIC_ENABLE_ANALYTICS=false

# External APIs
EXPO_PUBLIC_GOOGLE_MAPS_API_KEY=
EXPO_PUBLIC_SENTRY_DSN=
```

---

## TESTING STRATEGY

```typescript
// tests/components/Button.test.tsx
import { render, screen } from '@testing-library/react-native';
import { Button } from '@/components/ui/Button';

describe('Button', () => {
  it('renders correctly', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByRole('button', { name: 'Click me' })).toBeTruthy();
  });

  it('handles press', async () => {
    const onPress = jest.fn();
    render(<Button onPress={onPress}>Click me</Button>);
    fireEvent.press(screen.getByRole('button'));
    expect(onPress).toHaveBeenCalledTimes(1);
  });

  it('shows loading state', () => {
    render(<Button loading>Loading...</Button>);
    expect(screen.getByRole('button')).toBeDisabled();
  });
});
```

---

## DEPLOYMENT

### EAS Build
```bash
# Configure EAS
eas build:configure

# Build for iOS
eas build --platform ios --profile production

# Build for Android
eas build --platform android --profile production

# Submit to stores
eas submit --platform ios
eas submit --platform android
```

### EAS Config
```json
// eas.json
{
  "cli": {
    "version": ">= 5.0.0"
  },
  "build": {
    "development": {
      "developmentClient": true,
      "distribution": "internal"
    },
    "preview": {
      "distribution": "internal",
      "ios": {
        "simulator": true
      }
    },
    "production": {
      "ios": {
        "enterpriseProvisioning": "your-profile"
      },
      "android": {
        "buildType": "app-bundle"
      }
    }
  },
  "submit": {
    "production": {
      "ios": {
        "appleId": "your-apple-id",
        "ascAppId": "your-app-id"
      },
      "android": {
        "serviceAccountKeyPath": "./google-play-key.json",
        "track": "production"
      }
    }
  }
}
```

---

## CONTRIBUTING

1. Fork the repository
2. Create feature branch: `git checkout -b feat/amazing-feature`
2. Commit changes: `git commit -m 'feat: add amazing feature'`
3. Push to branch: `git push origin feat/amazing-feature`
4. Open Pull Request

---

## LICENSE

MIT License - see LICENSE file for details.

---

**Template Version:** 1.0
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)