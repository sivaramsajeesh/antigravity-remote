import React, { useState } from 'react';
import { Linking, Pressable, ScrollView, StyleSheet, Text } from 'react-native';
import type { NativeStackScreenProps } from '@react-navigation/native-stack';
import { SafeAreaView } from 'react-native-safe-area-context';

import type { RootStackParamList } from '../../App';

const DASHBOARD_URL = 'https://antigravity.google.com/';
const GUIDE_URL = 'https://antigravity.google/docs/remote-control/';

type Props = NativeStackScreenProps<RootStackParamList, 'RemoteControl'>;

export function RemoteControlScreen({ navigation }: Props) {
  const [failedUrl, setFailedUrl] = useState<string | null>(null);

  async function openLink(url: string) {
    setFailedUrl(null);
    try {
      await Linking.openURL(url);
    } catch {
      setFailedUrl(url);
    }
  }

  return (
    <SafeAreaView style={styles.screen} edges={['bottom', 'left', 'right']}>
      <ScrollView contentContainerStyle={styles.content}>
        <Text accessibilityRole="header" style={styles.title}>
          Continue from your phone
        </Text>

        <Text accessibilityRole="header" style={styles.heading}>On your laptop</Text>
        <Text style={styles.body}>
          In the Antigravity app, go to Settings → Application and turn on Enable Remote Control.
          Leave Antigravity open and your laptop awake and connected to the internet.
        </Text>

        <Text accessibilityRole="header" style={styles.heading}>On your phone</Text>
        <Text style={styles.body}>
          Open Google’s dashboard, sign in with the same Google account and select your laptop
          in the instance switcher. Open your conversation or start a new task.
        </Text>

        <Pressable
          accessibilityRole="link"
          onPress={() => void openLink(DASHBOARD_URL)}
          style={({ pressed }) => [styles.primary, pressed && styles.pressed]}
        >
          <Text style={styles.primaryLabel}>Open Antigravity in browser</Text>
        </Pressable>
        <Pressable
          accessibilityRole="link"
          onPress={() => void openLink(GUIDE_URL)}
          style={styles.secondary}
        >
          <Text style={styles.link}>Google’s setup and troubleshooting guide</Text>
        </Pressable>
        {failedUrl && (
          <Text accessibilityRole="alert" selectable style={styles.body}>
            Couldn’t open the browser. Open this address manually: {failedUrl}
          </Text>
        )}

        <Pressable
          accessibilityRole="button"
          onPress={() => navigation.navigate('Chat')}
          style={styles.secondary}
        >
          <Text style={styles.link}>Open the local SDK prototype</Text>
        </Pressable>
        <Text style={styles.note}>
          The prototype requires a local development server and uses its own conversations.
        </Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: '#0a0d16' },
  content: { alignSelf: 'center', width: '100%', maxWidth: 560, padding: 24 },
  title: { color: '#ffffff', fontSize: 30, fontWeight: '700', marginBottom: 24 },
  heading: { color: '#ffffff', fontSize: 17, fontWeight: '700', marginBottom: 6 },
  body: { color: '#cbd5e1', fontSize: 16, lineHeight: 24, marginBottom: 20 },
  primary: {
    alignItems: 'center',
    backgroundColor: '#4f46c7',
    borderRadius: 10,
    padding: 14,
    marginBottom: 8,
  },
  primaryLabel: { color: '#ffffff', fontSize: 16, fontWeight: '700', textAlign: 'center' },
  pressed: { opacity: 0.8 },
  secondary: { justifyContent: 'center', minHeight: 48, paddingVertical: 8 },
  link: { color: '#bdbaff', fontSize: 16, textDecorationLine: 'underline' },
  note: { color: '#a4aec0', fontSize: 14, lineHeight: 20 },
});
