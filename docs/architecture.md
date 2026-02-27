# AudioScribe Architecture

This document explains the technical architecture and design decisions behind AudioScribe.

## System Overview

AudioScribe is a modular real-time speaker diarization system built for macOS. It captures system audio, transcribes speech locally using whisper.cpp, identifies speakers, and displays results on an interactive timeline.

```
┌─────────────────────────────────────────────────────────────┐
│                       AudioScribe                            │
│                                                              │
│  ┌────────────┐   ┌─────────────┐   ┌──────────────┐       │
│  │   Audio    │──▶│     STT     │──▶│ Diarization  │       │
│  │  Capture   │   │  (Whisper)  │   │   Pipeline   │       │
│  └────────────┘   └─────────────┘   └──────────────┘       │
│        │                                      │              │
│        │                                      │              │
│        ▼                                      ▼              │
│  ┌────────────────────────────────────────────────────┐     │
│  │            Timeline Visualization (PyQt6)          │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Audio Capture (AudioTee)

**Purpose:** Capture system audio in real-time via Core Audio taps.

**Implementation:** `audioscribe/audio_sources.py`

**Key Features:**
- Uses macOS Core Audio API via AudioTee subprocess
- Captures speaker output (loopback) without drivers
- Outputs raw PCM audio stream (16kHz, mono, int16)
- Non-blocking chunk-based reading

**Flow:**
```python
AudioTeeSource
  ├─ spawn audiotee subprocess
  ├─ read stdout (raw PCM audio)
  ├─ convert int16 → float32 [-1.0, 1.0]
  └─ return audio chunks to pipeline
```

**Why AudioTee?**
- Direct Core Audio tap (no virtual devices)
- Requires Screen Recording permission only
- No driver installation needed
- Native macOS integration

### 2. Speech-to-Text (whisper.cpp)

**Purpose:** Convert audio to text with timestamps.

**Implementation:** `audioscribe/stt_whispercpp.py`

**Key Features:**
- Local, offline transcription (no cloud APIs)
- whisper.cpp optimized for Apple Silicon
- Core ML acceleration support
- Streaming inference on 8-second segments
- Optional tinydiarize mode for speaker detection

**Flow:**
```python
WhisperCppBackend
  ├─ buffer audio chunks (8 seconds)
  ├─ write WAV file to temp directory
  ├─ spawn whisper-cli subprocess
  ├─ parse JSON output
  ├─ extract segments with timestamps
  └─ return TranscriptSegment objects
```

**Whisper Invocation:**
```bash
whisper-cli \
  --model /path/to/model.bin \
  --language en \
  --threads 4 \
  --output-json \
  --no-timestamps \
  audio.wav
```

**With tinydiarize:**
```bash
whisper-cli \
  --model /path/to/model.bin \
  --tinydiarize \
  --output-json \
  audio.wav
```

**Output Format:**
```json
{
  "transcription": [
    {
      "timestamps": {"from": "00:00:00,000", "to": "00:00:02,000"},
      "offsets": {"from": 0, "to": 2000},
      "text": "Hello world",
      "speaker": "SPEAKER_00"
    }
  ]
}
```

### 3. Diarization Pipeline

**Purpose:** Identify and track different speakers.

**Implementation:** `audioscribe/diarization.py`

**Key Features:**
- Multiple modes: auto, speaker_id, turn_only
- Uses whisper tinydiarize when available
- Fallback to turn-based detection
- Speaker ID assignment and tracking

**Modes:**

**speaker_id mode (tinydiarize):**
- Uses whisper's built-in speaker detection
- Returns SPEAKER_00, SPEAKER_01, etc.
- Most accurate for multi-speaker scenarios

**turn_only mode:**
- Simple turn-based detection
- New segment = potential speaker change
- Less accurate but always works
- No dependency on tinydiarize

**auto mode:**
- Uses speaker_id if tinydiarize available
- Falls back to turn_only otherwise
- Recommended for general use

**Flow:**
```python
DiarizationBackend
  ├─ receive TranscriptSegment
  ├─ check for speaker_id from whisper
  ├─ if speaker_id exists → use it
  ├─ if not → assign turn-based speaker
  └─ emit DiarizationEvent
```

### 4. Pipeline Orchestrator

**Purpose:** Coordinate all components and manage the pipeline lifecycle.

**Implementation:** `audioscribe/pipeline.py`

**Key Features:**
- Manages component initialization
- Handles audio streaming
- Routes data between components
- Provides lifecycle methods (start, stop, run_for)
- Emits diarization events via callback

**Flow:**
```python
MacOSPipeline
  ├─ initialize components
  │   ├─ AudioTeeSource
  │   ├─ WhisperCppBackend
  │   └─ DiarizationBackend
  │
  ├─ start pipeline
  │   └─ start audio capture
  │
  ├─ main loop
  │   ├─ read audio chunk
  │   ├─ feed to STT backend
  │   ├─ get transcript segments
  │   ├─ feed to diarization
  │   ├─ get diarization events
  │   └─ emit via callback
  │
  └─ stop pipeline
      └─ cleanup resources
```

### 5. Configuration System

**Purpose:** Load and validate configuration from TOML files.

**Implementation:** `audioscribe/config.py`

**Key Features:**
- Type-safe dataclasses for configuration
- TOML parsing
- Default values
- Validation

**Structure:**
```python
PipelineConfig
  ├─ AudioConfig
  │   ├─ source
  │   ├─ audiotee_bin
  │   ├─ sample_rate
  │   └─ ...
  │
  ├─ STTConfig
  │   ├─ engine
  │   ├─ whisper_bin
  │   ├─ model_path
  │   └─ ...
  │
  └─ DiarizationConfig
      ├─ mode
      ├─ max_speakers
      └─ ...
```

### 6. Event System

**Purpose:** Define data structures for pipeline events.

**Implementation:** `audioscribe/events.py`

**Event Types:**

**TranscriptSegment:**
```python
@dataclass
class TranscriptSegment:
    start_ms: int      # Start timestamp
    end_ms: int        # End timestamp
    text: str          # Transcribed text
    speaker_id: str    # Optional speaker ID from whisper
```

**DiarizationEvent:**
```python
@dataclass
class DiarizationEvent:
    start_ms: int      # Start timestamp
    end_ms: int        # End timestamp
    text: str          # Transcribed text
    speaker_id: str    # Assigned speaker ID
    mode: str          # Diarization mode used
    confidence: float  # Confidence score
    source: str        # Source (e.g., "whisper_cpp")

    def to_dict(self) -> dict:
        # Convert to JSON-serializable dict
```

## Application Layer

### CLI Application

**File:** `audioscribe/cli.py`

**Purpose:** Command-line interface for validation and testing.

**Commands:**

**test-audio-capture:**
- Tests audio capture via AudioTee
- Reports sample rate and audio statistics
- Duration: configurable (default 10s)
- Validates: macOS permissions, AudioTee binary, audio device access

**test-transcription:**
- Tests transcription pipeline (capture + STT)
- Outputs JSON transcript segments
- Duration: configurable (default 30s)
- Validates: Audio capture, whisper.cpp binary, model file

**test-pipeline:**
- Tests complete pipeline (capture + STT + diarization)
- Outputs JSON diarization events with speaker IDs
- Duration: configurable (default 30s)
- Validates: Full system integration

**Usage:**
```bash
audioscribe-cli --config config.toml <command> --duration <seconds>
```

### GUI Application

**File:** `audioscribe/gui.py`

**Purpose:** Interactive PyQt6 timeline visualization.

**Components:**

**MainWindow:**
- Top-level application window
- Start/Stop controls
- Status display
- Layout management

**TimelineWidget:**
- Custom PyQt6 widget
- Renders speaker segments
- Time grid and labels
- Horizontal scrolling

**PipelineWorker:**
- QThread for background pipeline
- Runs pipeline in separate thread
- Emits events to GUI via signals
- Handles start/stop lifecycle

**Flow:**
```python
MainWindow
  ├─ create TimelineWidget
  ├─ create status label
  ├─ create control buttons
  │
  ├─ on "Start" clicked:
  │   ├─ create PipelineWorker thread
  │   ├─ connect signals
  │   ├─ start thread
  │   └─ update UI state
  │
  ├─ on event received:
  │   ├─ parse DiarizationEvent
  │   ├─ create UISegment
  │   ├─ append to timeline
  │   └─ update transcript view
  │
  └─ on "Stop" clicked:
      ├─ request worker stop
      ├─ wait for thread
      └─ update UI state
```

## Data Flow

### Complete Pipeline Flow

```
1. Audio Capture
   AudioTeeSource.read_chunk()
   └─▶ float32 numpy array [chunk_samples]

2. STT Processing
   WhisperCppBackend.ingest(audio_chunk)
   └─▶ List[TranscriptSegment]
       ├─ start_ms
       ├─ end_ms
       ├─ text
       └─ speaker_id (optional)

3. Diarization
   DiarizationBackend.process(segment)
   └─▶ DiarizationEvent
       ├─ start_ms
       ├─ end_ms
       ├─ text
       ├─ speaker_id (assigned)
       ├─ mode
       ├─ confidence
       └─ source

4. Event Emission
   Pipeline callback(event)
   └─▶ GUI/CLI handler
       └─▶ Display/Log
```

### Timing and Buffering

**Audio Chunks:**
- Size: 2048 samples (128ms at 16kHz)
- Read: Non-blocking with timeout
- Buffering: In STT backend until segment complete

**STT Segments:**
- Duration: 8 seconds (configurable)
- Overlap: None (discrete segments)
- Latency: 8s + processing time

**Diarization Events:**
- Timing: Same as transcript segments
- Emission: Immediate after diarization
- Display: Real-time on timeline

## Design Decisions

### Why Local Processing?

**Privacy:**
- No cloud APIs
- All data stays on device
- No API keys or authentication

**Performance:**
- Apple Silicon optimization
- Core ML acceleration
- Low latency

**Offline Operation:**
- No internet required
- Works anywhere
- No service dependencies

### Why whisper.cpp?

**Advantages:**
- Fast inference on Apple Silicon
- Core ML support
- Low memory footprint
- Active development

**Alternatives considered:**
- OpenAI Whisper (Python) - Slower, heavier
- Cloud APIs - Privacy concerns, cost
- Other local models - Less mature

### Why AudioTee?

**Advantages:**
- Native Core Audio integration
- No virtual devices
- Simple permission model
- Reliable capture

**Alternatives considered:**
- BlackHole/Loopback - Requires driver installation
- AVFoundation - More complex API
- SoundCard (Python) - Windows-focused

### Why PyQt6?

**Advantages:**
- Native look and feel
- Rich widget library
- Good performance
- Cross-platform (if needed)

**Alternatives considered:**
- Tkinter - Less polished
- wxPython - Older, less modern
- Web-based (Electron) - Heavier, slower

## Performance Considerations

### CPU Usage

**AudioTee:**
- Low (~1-2% CPU)
- Runs in separate process

**whisper.cpp:**
- High (~50-80% CPU during inference)
- Benefits from multiple cores
- Core ML offloads encoder to ANE

**GUI:**
- Low (~5-10% CPU)
- Most work on GPU for rendering

### Memory Usage

**Typical:**
- AudioScribe process: ~200-400 MB
- whisper.cpp process: ~500-800 MB
- Total: ~1 GB

**Whisper model sizes:**
- tiny.en: ~75 MB
- small.en: ~466 MB (loaded in memory)
- medium.en: ~1.5 GB

### Latency

**End-to-end latency:**
- Audio capture: Real-time (< 10ms)
- STT segment: 8 seconds (configurable)
- Processing time: 2-5 seconds (model-dependent)
- Total: ~10-13 seconds from speech to display

**Optimization strategies:**
- Smaller segment_seconds (4-6s) - Lower latency
- Faster model (tiny.en) - Lower accuracy
- More threads - Faster processing

## Error Handling

### Component Failures

**Audio capture failure:**
- Reason: Permission denied, device unavailable
- Handling: Emit error, stop pipeline
- Recovery: User grants permission, restart

**STT failure:**
- Reason: Model not found, whisper crash
- Handling: Log error, continue with empty segments
- Recovery: Fix model path, restart

**Diarization failure:**
- Reason: tinydiarize not available
- Handling: Fall back to turn-based mode
- Recovery: Automatic (hidden_fallback)

### Subprocess Management

**AudioTee:**
- Spawned at pipeline start
- Monitored via stdout
- Terminated at pipeline stop
- Cleaned up automatically

**whisper-cli:**
- Spawned per segment
- Short-lived (2-5 seconds)
- Cleaned up after JSON parsing
- Errors logged and handled

## Extensibility

### Adding New Audio Sources

Implement `AudioSource` protocol:
```python
class CustomAudioSource:
    def start(self) -> None:
        # Initialize audio capture

    def read_chunk(self, timeout_sec: float) -> np.ndarray | None:
        # Return audio chunk or None

    def stop(self) -> None:
        # Clean up resources
```

Register in `audio_sources.py`.

### Adding New STT Backends

Implement `STTBackend` protocol:
```python
class CustomSTTBackend:
    def ingest(self, audio: np.ndarray) -> List[TranscriptSegment]:
        # Process audio, return segments

    def flush(self) -> List[TranscriptSegment]:
        # Flush remaining audio
```

Register in `pipeline.py`.

### Adding New Diarization Modes

Extend `DiarizationBackend`:
```python
class CustomDiarizationBackend(DiarizationBackend):
    def process(self, segment: TranscriptSegment) -> DiarizationEvent:
        # Custom speaker identification logic
```

Register in `diarization.py`.

## Testing Strategy

### Unit Tests

**Location:** `tests/`

**Coverage:**
- Configuration loading
- Event creation
- Data structure validation

**Run:**
```bash
pytest tests/
```

### Integration Tests

**CLI checkpoints:**
- test-audio-capture (audio capture)
- test-transcription (STT pipeline)
- test-pipeline (full pipeline)

**Run:**
```bash
./scripts/validate_setup.sh
```

### Manual Testing

**GUI testing:**
1. Launch `python audioscribe/gui.py`
2. Click "Start"
3. Speak or play audio
4. Verify timeline updates
5. Check transcript accuracy

## Future Enhancements

### Potential Improvements

**Performance:**
- GPU acceleration for whisper
- Streaming whisper inference
- Parallel segment processing

**Features:**
- Export transcripts (TXT, SRT, JSON)
- Speaker profiles (save/load)
- Voice activity detection (pre-filter)
- Multiple audio sources simultaneously

**UI:**
- Edit speaker labels
- Search transcript
- Jump to timestamp
- Export timeline as image

**Diarization:**
- Advanced speaker embedding models
- Cross-segment speaker clustering
- Speaker verification

## Resources

### Dependencies

- [whisper.cpp](https://github.com/ggerganov/whisper.cpp)
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/)
- [numpy](https://numpy.org/)
- [tomli](https://github.com/hukkin/tomli)

### References

- [OpenAI Whisper](https://github.com/openai/whisper)
- [Core Audio Programming Guide](https://developer.apple.com/library/archive/documentation/MusicAudio/Conceptual/CoreAudioOverview/)
- [Speaker Diarization Literature](https://arxiv.org/abs/2012.01477)
