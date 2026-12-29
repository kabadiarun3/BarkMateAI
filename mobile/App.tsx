import React, { useState } from "react";
import {
  SafeAreaView, ScrollView, View, Text, TextInput, Pressable,
  ActivityIndicator, Alert
} from "react-native";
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

export default function App() {
  const [name, setName] = useState("");
  const [breed, setBreed] = useState("");
  const [recording, setRecording] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [context, setContext] = useState<string>("unknown");
  const [note, setNote] = useState("");
  const [feedbackBusy, setFeedbackBusy] = useState(false);
  const [feedbackSaved, setFeedbackSaved] = useState(false);
  const [recordingConsent, setRecordingConsent] = useState(false);
  const [savedObservation, setSavedObservation] = useState<{ context: string; note: string } | null>(null);
  const recorder = useAudioRecorder(RecordingPresets.HIGH_QUALITY);

  const start = async () => {
    if (!recordingConsent) {
      Alert.alert("Please review the recording notice", "Confirm that you have permission to record this situation and that no private conversation or bystander audio is intentionally being captured.");
      return;
    }
    try {
      const permission = await AudioModule.requestRecordingPermissionsAsync();
      if (!permission.granted) {
        Alert.alert("Microphone permission", "Allow microphone access to record a naturally occurring sound.");
        return;
      }
      await recorder.prepareToRecordAsync();
      recorder.record();
      setRecording(true);
      setResult(null);
      setFeedbackSaved(false);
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
      body.append("file", { uri: recorder.uri, name: "bark.m4a", type: "audio/mp4" } as any);
      body.append("dog_name", name.trim() || "My dog");
      body.append("breed", breed.trim());
      const response = await fetch(`${API_BASE_URL}/api/audio/analyze`, { method: "POST", body });
      if (!response.ok) throw new Error(`API error ${response.status}`);
      setResult(await response.json());
    } catch (error: any) {
      Alert.alert("Could not analyze", error?.message || "Check the API connection.");
    } finally {
      setBusy(false);
    }
  };

  const submitFeedback = async () => {
    // Friend-beta observations stay on this device; do not send owner notes to
    // the unauthenticated demo API or collect them centrally.
    setFeedbackBusy(true);
    setSavedObservation({ context, note: note.trim() });
    setFeedbackSaved(true);
    setFeedbackBusy(false);
    Alert.alert("Observation saved on this device", "This note has not been uploaded. It is your observation, not a verified emotion label.");
  };

  const buttonStyle = {
    backgroundColor: "#245BDB", padding: 16, borderRadius: 14,
    alignItems: "center" as const, marginTop: 12
  };
  const cardStyle = {
    backgroundColor: "white", padding: 18, borderRadius: 18, marginBottom: 16
  };

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: "#F4F7FC" }}>
      <ScrollView contentContainerStyle={{ padding: 22 }}>
        <Text style={{ fontSize: 30, fontWeight: "800", color: "#183153" }}>BarkMate AI</Text>
        <Text style={{ color: "#64748B", marginTop: 6, marginBottom: 22 }}>
          Understand behaviour. Don't guess what your dog is saying.
        </Text>

        <View style={cardStyle}>
          <Text style={{ fontWeight: "700", marginBottom: 12 }}>DOG PROFILE</Text>
          <TextInput placeholder="Dog's name" value={name} onChangeText={setName}
            style={{ backgroundColor: "#F1F5F9", padding: 13, borderRadius: 10, marginBottom: 10 }} />
          <TextInput placeholder="Breed (optional)" value={breed} onChangeText={setBreed}
            style={{ backgroundColor: "#F1F5F9", padding: 13, borderRadius: 10 }} />
        </View>

        <View style={cardStyle}>
          <Text style={{ fontWeight: "700", marginBottom: 8 }}>BARK RECORDING</Text>
          <Text style={{ color: "#64748B", lineHeight: 21 }}>
            Friend-test prototype: audio is sent to the BarkMate demo server for a demo response. The current endpoint does not save the audio file, but this is not a production privacy guarantee. Avoid people speaking, private conversations, children, and sensitive locations. Never frighten or provoke a dog to obtain a recording.
          </Text>
          <Pressable onPress={() => setRecordingConsent(!recordingConsent)} style={{ flexDirection: "row", alignItems: "center", marginTop: 12, paddingVertical: 8 }}>
            <Text style={{ fontSize: 20, marginRight: 10, color: "#245BDB" }}>{recordingConsent ? "☑" : "☐"}</Text>
            <Text style={{ flex: 1, color: "#334155", lineHeight: 20 }}>I have permission to record this naturally occurring situation and understand the audio is sent to the demo server.</Text>
          </Pressable>
          <Pressable style={[buttonStyle, (busy || feedbackBusy) && { opacity: 0.6 }]}
            disabled={busy || feedbackBusy} onPress={recording ? stop : start}>
            <Text style={{ color: "white", fontWeight: "700" }}>
              {recording ? "Stop and upload" : "●  Record a sound"}
            </Text>
          </Pressable>
          {busy && <ActivityIndicator style={{ marginTop: 14 }} />}
        </View>

        {result && (
          <View style={cardStyle}>
            <Text style={{ fontWeight: "700" }}>ANALYSIS STATUS</Text>
            <Text style={{ fontSize: 18, fontWeight: "700", marginTop: 8, color: "#183153" }}>
              {result.classification}
            </Text>
            <Text style={{ color: "#64748B", marginTop: 8 }}>{result.explanation}</Text>
            <Text style={{ color: "#B45309", fontWeight: "700", marginTop: 12 }}>
              DEMO ONLY — not an AI prediction
            </Text>
          </View>
        )}

        <View style={cardStyle}>
          <Text style={{ fontWeight: "700", marginBottom: 8 }}>WHAT WAS HAPPENING?</Text>
          <Text style={{ color: "#64748B", marginBottom: 12, lineHeight: 20 }}>
            Your observation stays on this device in this prototype. It is not uploaded or treated as a verified emotion label. It may be lost if you clear app data or uninstall the app.
          </Text>
          {CONTEXTS.map(([value, label]) => (
            <Pressable key={value} onPress={() => { setContext(value); setFeedbackSaved(false); }}
              style={{
                padding: 12, borderRadius: 10, marginBottom: 7,
                backgroundColor: context === value ? "#DBEAFE" : "#F1F5F9",
                borderWidth: context === value ? 1 : 0,
                borderColor: "#245BDB"
              }}>
              <Text style={{ color: "#183153", fontWeight: context === value ? "700" : "500" }}>
                {context === value ? "●  " : "○  "}{label}
              </Text>
            </Pressable>
          ))}
          <TextInput placeholder="Optional note (e.g. delivery person at the gate)"
            value={note} onChangeText={(value) => { setNote(value); setFeedbackSaved(false); }}
            multiline maxLength={500}
            style={{ backgroundColor: "#F1F5F9", padding: 13, borderRadius: 10, minHeight: 72, textAlignVertical: "top" }} />
          <Pressable style={[buttonStyle, feedbackBusy && { opacity: 0.6 }]}
            disabled={feedbackBusy || feedbackSaved} onPress={submitFeedback}>
            {feedbackBusy ? <ActivityIndicator color="white" /> :
              <Text style={{ color: "white", fontWeight: "700" }}>
                {feedbackSaved ? "Feedback saved ✓" : "Save my observation"}
              </Text>}
          </Pressable>
        </View>

        {savedObservation && <View style={cardStyle}>
          <Text style={{ fontWeight: "700" }}>LAST LOCAL OBSERVATION</Text>
          <Text style={{ color: "#64748B", marginTop: 6 }}>Context: {CONTEXTS.find(([value]) => value === savedObservation.context)?.[1] || "Not sure"}</Text>
          <Text style={{ color: "#64748B", marginTop: 4 }}>Note: {savedObservation.note || "No note added"}</Text>
          <Text style={{ color: "#64748B", marginTop: 6, fontSize: 12 }}>Stored only in this app session; not uploaded.</Text>
        </View>}

        <Text style={{ fontSize: 12, color: "#94A3B8", textAlign: "center", marginTop: 4 }}>
          BarkMate AI friend-test prototype · Demo audio response only · Not translation, emotion detection, or veterinary advice.
        </Text>
      </ScrollView>
    </SafeAreaView>
  );
}
