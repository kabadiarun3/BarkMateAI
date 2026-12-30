import React, { useState } from "react";
import {
  SafeAreaView, ScrollView, View, Text, TextInput, Pressable,
  ActivityIndicator, Alert
} from "react-native";
import * as Speech from "expo-speech";
import { ExpoSpeechRecognitionModule, useSpeechRecognitionEvent } from "expo-speech-recognition";
import { AudioModule, useAudioRecorder, RecordingPresets } from "expo-audio";
import { API_BASE_URL } from "./src/config";

const CONTEXTS = [
  ["doorbell_or_visitor", "Doorbell / visitor"],
  ["play", "During play"],
  ["left_alone", "When left alone"],
  ["outside_sound", "Outside sound"],
  ["attention", "Seeking attention"],
  ["unknown", "Not sure"]
] as const;

const CUES = [
  { id: "sit", label: "Sit", phrases: { "en-US": "Sit.", "ta-IN": "உட்கார்.", "hi-IN": "बैठो।" } },
  { id: "stay", label: "Stay", phrases: { "en-US": "Stay.", "ta-IN": "அப்படியே இரு.", "hi-IN": "रुको।" } },
  { id: "come", label: "Come here", phrases: { "en-US": "Come here.", "ta-IN": "இங்கே வா.", "hi-IN": "यहाँ आओ।" } },
  { id: "leave_it", label: "Leave it", phrases: { "en-US": "Leave it.", "ta-IN": "அதை விடு.", "hi-IN": "इसे छोड़ दो।" } },
  { id: "good_dog", label: "Praise", phrases: { "en-US": "Good dog!", "ta-IN": "நல்ல நாய்!", "hi-IN": "शाबाश!" } },
  { id: "gentle", label: "Gentle reassurance", phrases: { "en-US": "It's okay. You're safe.", "ta-IN": "பரவாயில்லை. நீ பாதுகாப்பாக இருக்கிறாய்.", "hi-IN": "कोई बात नहीं। तुम सुरक्षित हो।" } }
] as const;

function suggestCue(message: string): string | null {
  const value = message.toLocaleLowerCase();
  if (["sit", "உட்கார்", "बैठो"].some(word => value.includes(word))) return "sit";
  if (["stay", "wait", "நில்", "இரு", "रुको"].some(word => value.includes(word))) return "stay";
  if (["come", "here", "வா", "இங்கே", "आओ"].some(word => value.includes(word))) return "come";
  if (["leave", "stop", "drop", "விடு", "நிறுத்து", "छोड़"].some(word => value.includes(word))) return "leave_it";
  if (["good", "praise", "நல்ல", "சூப்பர்", "शाबाश"].some(word => value.includes(word))) return "good_dog";
  if (["calm", "safe", "okay", "அமைதி", "பரவாயில்லை", "शांत"].some(word => value.includes(word))) return "gentle";
  return null;
}

type Turn = { id: number; speaker: "Human" | "BarkMate"; text: string; kind: string };

export default function App() {
  const [name, setName] = useState("");
  const [breed, setBreed] = useState("");
  const [recording, setRecording] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [context, setContext] = useState<string>("unknown");
  const [note, setNote] = useState("");
  const [feedbackSaved, setFeedbackSaved] = useState(false);
  const [recordingConsent, setRecordingConsent] = useState(false);
  const [savedObservation, setSavedObservation] = useState<{ context: string; note: string } | null>(null);
  const [humanText, setHumanText] = useState("");
  const [language, setLanguage] = useState("en-US");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [speaking, setSpeaking] = useState(false);
  const [listening, setListening] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [speechError, setSpeechError] = useState("");
  const [suggestedCueId, setSuggestedCueId] = useState<string | null>(null);
  const recorder = useAudioRecorder(RecordingPresets.HIGH_QUALITY);

  useSpeechRecognitionEvent("start", () => { setListening(true); setSpeechError(""); });
  useSpeechRecognitionEvent("end", () => setListening(false));
  useSpeechRecognitionEvent("result", event => {
    const text = event.results?.[0]?.transcript || "";
    if (text) setTranscript(text);
  });
  useSpeechRecognitionEvent("error", event => {
    setListening(false);
    setSpeechError(event.message || event.error || "Speech recognition failed.");
  });

  const addTurn = (speaker: Turn["speaker"], text: string, kind: string) => {
    setTurns(previous => [...previous, { id: Date.now() + previous.length, speaker, text, kind }]);
  };

  const start = async () => {
    if (!recordingConsent) {
      Alert.alert("Recording notice", "Confirm you have permission to record this naturally occurring situation and will avoid private conversations and bystander audio.");
      return;
    }
    try {
      const permission = await AudioModule.requestRecordingPermissionsAsync();
      if (!permission.granted) {
        Alert.alert("Microphone permission", "Allow microphone access to record a naturally occurring dog sound.");
        return;
      }
      await recorder.prepareToRecordAsync();
      recorder.record();
      setRecording(true);
      setResult(null);
    } catch (error: any) {
      Alert.alert("Recording could not start", error?.message || "Please try again.");
    }
  };

  const stop = async () => {
    setRecording(false);
    setBusy(true);
    try {
      await recorder.stop();
      if (!recorder.uri) throw new Error("No audio file was created.");
      const body = new FormData();
      body.append("file", { uri: recorder.uri, name: "dog-sound.m4a", type: "audio/mp4" } as any);
      body.append("dog_name", name.trim() || "My dog");
      body.append("breed", breed.trim());
      const response = await fetch(`${API_BASE_URL}/api/audio/analyze`, { method: "POST", body });
      if (!response.ok) throw new Error(`API error ${response.status}`);
      const data = await response.json();
      setResult(data);
      addTurn("BarkMate", data.explanation || "Audio received.", "dog_audio_demo");
    } catch (error: any) {
      Alert.alert("Could not analyze", error?.message || "Check the API connection.");
    } finally {
      setBusy(false);
    }
  };

  const startHumanSpeech = async () => {
    try {
      const permission = await ExpoSpeechRecognitionModule.requestPermissionsAsync();
      if (!permission.granted) {
        Alert.alert("Speech permission", "Allow speech recognition to capture your spoken message.");
        return;
      }
      setTranscript("");
      ExpoSpeechRecognitionModule.start({ lang: language, interimResults: true, continuous: false, requiresOnDeviceRecognition: false });
    } catch (error: any) {
      setSpeechError(error?.message || "Speech recognition is unavailable on this device.");
    }
  };

  const stopHumanSpeech = () => ExpoSpeechRecognitionModule.stop();

  const sendHumanMessage = () => {
    const message = (humanText || transcript).trim();
    if (!message) return;
    addTurn("Human", message, "human_message");
    setSuggestedCueId(suggestCue(message));
    setHumanText("");
    addTurn("BarkMate", "I can suggest a familiar training cue when your words clearly match one. Please confirm before playing it. This is simple phrase matching, not AI understanding of dog language.", "cue_suggestion_notice");
  };

  const speakCue = async (cue: typeof CUES[number]) => {
    if (speaking) return;
    setSpeaking(true);
    const phrase = cue.phrases[language as keyof typeof cue.phrases] || cue.phrases["en-US"];
    addTurn("BarkMate", phrase, `dog_cue:${cue.id}`);
    Speech.speak(phrase, {
      language,
      rate: 0.82,
      onDone: () => setSpeaking(false),
      onStopped: () => setSpeaking(false),
      onError: () => setSpeaking(false)
    });
  };

  const submitFeedback = () => {
    setSavedObservation({ context, note: note.trim() });
    setFeedbackSaved(true);
    Alert.alert("Observation saved on this device", "This is your observation, not a verified emotion label. It has not been uploaded.");
  };

  const buttonStyle = {
    backgroundColor: "#245BDB", padding: 15, borderRadius: 13,
    alignItems: "center" as const, marginTop: 10
  };
  const cardStyle = {
    backgroundColor: "white", padding: 17, borderRadius: 17, marginBottom: 15
  };

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: "#F4F7FC" }}>
      <ScrollView contentContainerStyle={{ padding: 20 }}>
        <Text style={{ fontSize: 30, fontWeight: "800", color: "#183153" }}>BarkMate AI</Text>
        <Text style={{ color: "#64748B", marginTop: 5, marginBottom: 18 }}>
          A two-way communication research prototype for dogs and humans.
        </Text>

        <View style={cardStyle}>
          <Text style={{ fontWeight: "800", marginBottom: 10 }}>DOG PROFILE</Text>
          <TextInput placeholder="Dog's name" value={name} onChangeText={setName}
            style={{ backgroundColor: "#F1F5F9", padding: 12, borderRadius: 10, marginBottom: 9 }} />
          <TextInput placeholder="Breed (optional)" value={breed} onChangeText={setBreed}
            style={{ backgroundColor: "#F1F5F9", padding: 12, borderRadius: 10 }} />
        </View>

        <View style={cardStyle}>
          <Text style={{ fontWeight: "800", marginBottom: 8 }}>1 · DOG → HUMAN</Text>
          <Text style={{ color: "#64748B", lineHeight: 20 }}>
            Record a naturally occurring dog sound. The hosted endpoint is still demo-only and does not interpret the bark yet. Audio is sent to the demo server and is not retained by this endpoint.
          </Text>
          <Pressable onPress={() => setRecordingConsent(!recordingConsent)} style={{ flexDirection: "row", alignItems: "center", marginTop: 10 }}>
            <Text style={{ fontSize: 20, marginRight: 9, color: "#245BDB" }}>{recordingConsent ? "☑" : "☐"}</Text>
            <Text style={{ flex: 1, color: "#334155" }}>I have permission to record and will avoid private conversations and bystander audio.</Text>
          </Pressable>
          <Pressable style={buttonStyle} disabled={busy} onPress={recording ? stop : start}>
            <Text style={{ color: "white", fontWeight: "700" }}>{recording ? "Stop and upload" : "●  Record dog sound"}</Text>
          </Pressable>
          {busy && <ActivityIndicator style={{ marginTop: 12 }} />}
          {result && <View style={{ marginTop: 12 }}>
            <Text style={{ color: "#183153", fontWeight: "700" }}>{result.classification}</Text>
            <Text style={{ color: "#64748B", marginTop: 5 }}>{result.explanation}</Text>
            <Text style={{ color: "#B45309", fontWeight: "700", marginTop: 8 }}>DEMO ONLY — not an AI interpretation</Text>
          </View>}
        </View>

        <View style={cardStyle}>
          <Text style={{ fontWeight: "800", marginBottom: 8 }}>2 · HUMAN → DOG</Text>
          <Text style={{ color: "#64748B", lineHeight: 20, marginBottom: 10 }}>
            Type what you want to tell your dog, then choose a familiar cue. BarkMate will speak the selected cue aloud. Use cues your dog has already learned; hearing a phrase does not guarantee understanding.
          </Text>
          <TextInput placeholder="Speak or type a message to your dog…" value={humanText} onChangeText={setHumanText}
            multiline style={{ backgroundColor: "#F1F5F9", padding: 12, borderRadius: 10, minHeight: 62, textAlignVertical: "top" }} />
          <Pressable style={[buttonStyle, { backgroundColor: listening ? "#B45309" : "#245BDB" }]} onPress={listening ? stopHumanSpeech : startHumanSpeech}>
            <Text style={{ color: "white", fontWeight: "700" }}>{listening ? "Stop listening" : "🎙 Speak your message"}</Text>
          </Pressable>
          {transcript ? <Text style={{ color: "#334155", marginTop: 8 }}>Recognized: {transcript}</Text> : null}
          {speechError ? <Text style={{ color: "#B45309", marginTop: 8 }}>{speechError}</Text> : null}
          <Pressable style={buttonStyle} onPress={sendHumanMessage}>
            <Text style={{ color: "white", fontWeight: "700" }}>Add message to conversation</Text>
          </Pressable>
          {suggestedCueId && <View style={{ backgroundColor: "#EFF6FF", borderRadius: 12, padding: 12, marginTop: 12 }}>
            <Text style={{ color: "#183153", fontWeight: "700" }}>Suggested familiar cue: {CUES.find(c => c.id === suggestedCueId)?.label}</Text>
            <Text style={{ color: "#64748B", marginTop: 4 }}>Phrase match only. Confirm only if this is a cue your dog has learned.</Text>
            <Pressable style={buttonStyle} onPress={() => { const cue = CUES.find(c => c.id === suggestedCueId); if (cue) speakCue(cue); }}>
              <Text style={{ color: "white", fontWeight: "700" }}>Confirm and speak cue</Text>
            </Pressable>
          </View>}
          <Text style={{ fontWeight: "700", marginTop: 16, marginBottom: 8 }}>Choose a familiar cue to speak</Text>
          <Text style={{ color: "#64748B", marginBottom: 8 }}>Voice language</Text>
          <View style={{ flexDirection: "row", gap: 8 }}>
            {([{ id: "en-US", label: "English" }, { id: "ta-IN", label: "Tamil" }, { id: "hi-IN", label: "Hindi" }]).map(item => (
              <Pressable key={item.id} onPress={() => setLanguage(item.id)}
                style={{ padding: 10, borderRadius: 9, backgroundColor: language === item.id ? "#DBEAFE" : "#F1F5F9", borderWidth: language === item.id ? 1 : 0, borderColor: "#245BDB" }}>
                <Text style={{ color: "#183153", fontWeight: "600" }}>{item.label}</Text>
              </Pressable>
            ))}
          </View>
          {CUES.map(cue => (
            <Pressable key={cue.id} disabled={speaking} onPress={() => speakCue(cue)}
              style={{ padding: 13, borderRadius: 10, backgroundColor: "#F1F5F9", marginTop: 8, opacity: speaking ? 0.55 : 1 }}>
              <Text style={{ color: "#183153", fontWeight: "700" }}>▶  {cue.label}</Text>
              <Text style={{ color: "#64748B", marginTop: 3 }}>{cue.phrases[language as keyof typeof cue.phrases]}</Text>
            </Pressable>
          ))}
          {speaking && <Text style={{ color: "#245BDB", marginTop: 10 }}>Speaking cue…</Text>}
        </View>

        <View style={cardStyle}>
          <Text style={{ fontWeight: "800", marginBottom: 8 }}>3 · CONVERSATION</Text>
          <Text style={{ color: "#64748B", marginBottom: 10 }}>Session-only conversation history. It is not uploaded or retained after the app session ends.</Text>
          {turns.length === 0 ? <Text style={{ color: "#94A3B8" }}>Your conversation will appear here.</Text> : turns.map(turn => (
            <View key={turn.id} style={{ padding: 10, borderRadius: 9, backgroundColor: turn.speaker === "Human" ? "#EAF2FF" : "#F1F5F9", marginBottom: 7 }}>
              <Text style={{ color: "#183153", fontWeight: "700" }}>{turn.speaker}</Text>
              <Text style={{ color: "#334155", marginTop: 3 }}>{turn.text}</Text>
            </View>
          ))}
          {turns.length > 0 && <Pressable onPress={() => setTurns([])} style={{ padding: 10, alignSelf: "flex-start" }}>
            <Text style={{ color: "#B45309", fontWeight: "700" }}>Clear conversation</Text>
          </Pressable>}
        </View>

        <View style={cardStyle}>
          <Text style={{ fontWeight: "800", marginBottom: 8 }}>OWNER OBSERVATION</Text>
          <Text style={{ color: "#64748B", marginBottom: 10 }}>Your observation remains on this device in this session. It is not a verified emotion label.</Text>
          {CONTEXTS.map(([value, label]) => (
            <Pressable key={value} onPress={() => { setContext(value); setFeedbackSaved(false); }}
              style={{ padding: 11, borderRadius: 9, marginBottom: 6, backgroundColor: context === value ? "#DBEAFE" : "#F1F5F9" }}>
              <Text style={{ color: "#183153", fontWeight: context === value ? "700" : "500" }}>{context === value ? "●  " : "○  "}{label}</Text>
            </Pressable>
          ))}
          <TextInput placeholder="Optional situation note" value={note} onChangeText={v => { setNote(v); setFeedbackSaved(false); }}
            multiline maxLength={500} style={{ backgroundColor: "#F1F5F9", padding: 12, borderRadius: 10, minHeight: 60, textAlignVertical: "top" }} />
          <Pressable style={buttonStyle} disabled={feedbackSaved} onPress={submitFeedback}>
            <Text style={{ color: "white", fontWeight: "700" }}>{feedbackSaved ? "Observation saved ✓" : "Save observation"}</Text>
          </Pressable>
          {savedObservation && <Text style={{ color: "#64748B", marginTop: 10 }}>Last observation: {CONTEXTS.find(([v]) => v === savedObservation.context)?.[1]} — {savedObservation.note}</Text>}
        </View>

        <Text style={{ fontSize: 12, color: "#94A3B8", textAlign: "center", marginBottom: 20 }}>
          BarkMate AI research prototype. Human speech recognition, live bark interpretation, and validated dog-directed communication are not yet connected.
        </Text>
      </ScrollView>
    </SafeAreaView>
  );
}
