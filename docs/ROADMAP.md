# Roadmap: the Ableton MCP for Mac White

Scope: the fork at `/Users/marcsperzel/code/music/macwhite/production/ableton-mcp` and the `dj produce` layer in `/Users/marcsperzel/code/music/macwhite/app/core/produce/`. It merges five research streams (upstream, peers plus the Live API, code audit, friction log, producer workflow).

I re-checked four audit claims in the code myself, read-only:
- `MCP_Server/tools/live.py:325` does `import live_save as saver`, but `pyproject.toml:31` packages only `MCP_Server`, `cli` and `cli.commands`.
- `tools/live.py:80` LONG has no `live_batch`, while `handlers/dispatch.py:1398` `_LONG` has it.
- `AbletonMCP_Remote_Script/__init__.py:154` decodes each chunk on its own.
- `dispatch.py:1342` is the only `begin_undo_step` in the Remote Script.

This session's deferred tool list has no `mcp__ableton__live_save`, so the running server predates #39.

---

## 1. Principles

1. **Never mislead about what is heard.** A tool that builds, measures or A/Bs a part says what is muted, soloed, overridden or routed elsewhere, and refuses when that makes the result meaningless. "In the set" is not "heard".
2. **One call per producer intent.** "A/B these three bass lines", "hand Live back", "build this kit" are each one call. Waits, polls and clean-up happen inside the tool, never in the caller.
3. **Every write is verified by a read-back.** The reply states what Live now plays or holds, in shown units, never "ok". A pending job means "not done".
4. **Addressed by name, refused when ambiguous.** No default indices. A missing or ambiguous target errors with the names that exist. An optional identity token stops a write if the target changed since the read.
5. **One tool call = one Cmd+Z.** The reply says so.
6. **Live is Marc's while he works in it.** The Remote Script enforces this (policy file, lease, hands-off mode), not agent memory.
7. **The guards live where every caller passes.** Inside the Remote Script, or in one shared Python client. `dj produce`, heredocs and MCP tools all get the same behaviour.
8. **Respect the main thread and memory.** Every LOM touch runs on Live's main thread, time-sliced, under the existing memory guard.

---

## 2. The waves

Legend: **RS** = Remote Script (`AbletonMCP_Remote_Script/handlers/*`, hot-reloadable; `__init__.py` needs a Live restart). **SRV** = MCP server (`MCP_Server/`). **ALS** = saved-set route (`MCP_Server/saved_set.py`). **M4L** = Max for Live device. **APP** = `app/core/produce`.

Tests: **FL** = `tests/fake_live.py` + pytest. **TMP** = tmp files / tmp .als. **LC** = live check on a **scratch set**, only when Marc is not in Live.

### Wave 0: the restart bundle (one Live restart, scheduled with Marc)

These changes touch `__init__.py`, which cannot be hot-reloaded. Ship them together as one deploy plus one restart, at a time Marc picks.

**W0.1 Framing fix (S).**
- **What:** accumulate bytes, decode only a complete command, cap the buffer at 16 MB, close the connection after any framing error.
- **Why:** `__init__.py:145,154` decodes each `recv(8192)` chunk separately and `:178` continues after a ValueError. A multi-byte character ("—", "é", emoji group names such as 🎸 BASS) split at 8 KB desyncs the socket for good. Our biggest payloads (live_batch, automate lanes, note grids) are the ones at risk. Upstream fixed it in https://github.com/ahujasid/ableton-mcp/commit/7e90cd6.
- **Tests:** FL bytewise-framing test (port upstream's `tests/test_connection.py`, from 70145e8): send a payload with "—" split at byte 8191, assert one clean reply.

**W0.2 Kill index defaults (S).**
- **What:** every legacy `params.get('track_index', 0)` (`__init__.py:208-300`, `dispatch.py:31,75,125` and others) becomes required. A missing value errors with "track_index is required".
- **Why:** the 08.09 empty-params probe defaulted to track 0, fired an empty slot and killed the KICK's arrangement playback (`feedback_never_probe_ableton_with_empty_params.md`).
- **Tests:** FL, each legacy command called with `{}` must raise.

**W0.3 Remove fake freeze/export (S).**
- **What:** `freeze_track`, `unfreeze_track` and `export_track_audio` either refuse with "Live's API cannot freeze; freeze by hand (Cmd+Opt+F)" or are removed.
- **Why:** `handlers/audio.py:732-813` sets `track.freeze`, which is not in the Track LOM (only `is_frozen` and `can_be_frozen` exist: https://docs.cycling74.com/apiref/lom/track/). The "export" tells you to copy a file by hand. They are still dispatched from `__init__.py:38-39,856-866`.
- **Tests:** FL refusal test. LC: a read-only `hasattr(track,'freeze')` check first, to confirm.

**W0.4 Slim `__init__.py` to socket + `dispatch.execute` (M, optional in this bundle).**
- **What:** move the 22 hard-wired `elif` branches and `_dispatch_modifying` into handlers, so future fixes never need a restart.
- **Why:** every bug in that path currently waits for a restart. If time is short, do W0.1-W0.3 now and this one at the next restart.

### Wave 1: trust and speed (biggest friction killers, all S/M)

**W1.1 `live_save` that works (S).**
- **What:** `live_save(as_path=None) -> {saved, at}`.
- **Why:** the current tool cannot import from the installed server (see above). It also rglobs all of `~/Music/Ableton` every 0.3 s (`MCP_Server/live_save.py:17-33,52-56`), which misses sets kept elsewhere and can report the wrong .als. Saving gates `live_automate(saved=True)`, Suno Bridge and backups.
- **How:** SRV.
  - Change the import to `from MCP_Server import live_save as saver`.
  - Read `song.file_path` with one lom_get (already used at `saved_set.py:719,792`) and wait for that one file's mtime to pass t0.
  - Keep rglob only when `file_path` is empty (a never-saved set).
- **Tests:** FL/TMP calls the *registered* tool without the sys.path hack in `tests/test_live_save.py:9`; tmp-file mtime test.

**W1.2 One client, tool names everywhere, honest errors (S).**
- **What:**
  - (a) The dispatcher accepts every MCP tool name as an alias (`live_browser_find` → `browser_find`, `live_simpler` → `simpler_region`, `live_automation`, `live_automate_status`). "Unknown command" lists the nearest names with difflib, like `lom.names_hint` does.
  - (b) A shared `MCP_Server/client.py: Live` with methods named like the tools. Both the tools and `dj produce` use it, so waits (the locator poll at `tools/live.py:382-397`, meters status, automate status) run for every caller.
  - (c) The timeout table comes from the script (`dispatch.timeout`) over the handshake, and `live_batch`, `live_scenes` and `live_warp` become long.
  - (d) A partial read after a socket timeout raises "not finished" instead of "Is Live open…" (`connection.py:66-85,152-155`, `tools/live.py:95-96`).
  - (e) The pump answers a command it drops after `STALE_S` with "dropped unrun after N s behind <cmd>" instead of silence (`pump.py:21,53-56`).
  - (f) The health check sends a real main-thread read instead of a 0-byte send (`server.py:54-55,72`), and `call()` reconnects once.
- **Why:**
  - On 28-29.11 the assistant made 134 raw `send_command` heredocs and 0 MCP calls, so the MCP-only guards never ran.
  - Unknown-command errors: 32 in all, 22 of them `live_browser_find`.
  - live_batch gets 15 s on the client while Live works on it for 60 s.
- **How:** RS (aliases, pump reply) + SRV (client, timeouts, errors).
- **Tests:** FL: aliases resolve; dropped-job reply; partial-chunk timeout raises TimeoutError; long-job table matches.

**W1.3 Safety policy + one writer at a time + hands-off (S/M).**
- **What:**
  - `~/.config/ableton-mcp/safety.json` (or `ABLETON_MCP_SAFETY_CONFIG`) is read on every command in `dispatch.execute`. Fields: `read_only`, `allow: {delete, playback, record, mixer, routing, structure, edit, undo}`, `deny_commands`. With no file, delete is off. A malformed file refuses every write. No tool can change it.
  - `dj produce hands-off on|off` writes it.
  - A lease: writing jobs take an `fcntl` lock in `connection.py` (owner, job, since). A second writer is refused with "Live is busy with <job> since <t>".
- **Why:**
  - An audit agent started playback during Marc's export.
  - Two jobs drove Live at once and left a REC track.
  - The rule "no subagent with Live access" is enforced only by convention (`docs/START_NEXT_TRACK.md:51`; `docs/learnings/2026-11-27-turn-off-the-lights.md:65`).
- **How:** RS gate (hot-reloadable, needs a category per registry entry) + SRV lease + APP CLI. The model is upstream https://github.com/ahujasid/ableton-mcp/commit/7b6d613 and `docs/integration-safety.md`.
- **Tests:** FL: read_only refuses every `writes` command and allows reads; malformed file refuses all writes; missing file refuses delete. Two-process lease test with TMP.

**W1.4 One undo step per tool call + `live_undo` (S).**
- **What:**
  - Add a `writes` flag to the registry, separate from `modifying`, which today only means "run on the main thread" (`dispatch.py:1182-1190`).
  - Wrap every `writes` command in `begin_undo_step/end_undo_step`, balanced on failure. Exclude automate, automate_check and meters, whose guards count undos themselves (`dispatch.py:1632-1664`).
  - `live_undo(n=1) / live_redo()` report `can_undo/can_redo`.
- **Why:** a 12-change `live_set` or a 24-copy duplicate costs Marc many Cmd+Z. "Revert on first loss" needs one step.
- **How:** RS, following upstream https://github.com/ahujasid/ableton-mcp/commit/4e5798e.
- **Tests:** FL counts begin/end pairs per command, including on exceptions.

**W1.5 Build handshake (S).**
- **What:** `script_info -> {build_id, init_hash, handlers_hash, live_version, capabilities}`. The server compares it with the repo on first connect, and `live_overview`'s head warns "Live runs X, repo is Y; restart needed for __init__.py".
- **Why:** hot reload of handlers combined with a restart-only `__init__.py` gives confusing mid-session failures (`deploy.sh:21-28`).
- **How:** RS + SRV. Modelled on upstream `MCP_Server/script_handshake.py` and https://github.com/ahujasid/ableton-mcp/commit/423855e, plus the whybothercoding `build_id`.
- **Tests:** FL hash mismatch → warning line.

**W1.6 `live_heard` + mute visibility + shared preflight (M). Top friction item.**
- **What:**
  - `live_heard(bars="49-64" | scene="LINE B", tracks=None) -> {heard:[{track, dB?}], silent:[{track, why: "track muted"|"group 🥁 DRUMS muted"|"clip muted"|"solo elsewhere"|"offline media"|"Session clip overrides"}], via:[{track, from}]}`.
  - Overview rows get a MUTED/SOLO prefix.
  - `live_scenes list` marks muted tracks per clip.
  - One RS function `preflight(bars|scene, allow_muted=[])` refuses `record_many`, `preview.render`, `live_meters` and `live_ab` when material in the range is silent, unless the caller passes `allow_muted=`.
- **Why:**
  - CLAP muted through 4 A/B rounds ("basic mistakes").
  - The demo was uploaded with the stab and vocal muted (`production/tracks/stank-face/README.md:8,17,21`).
  - The arrangement was built with the vocals muted on 29.11 12:35-12:42.
  - Mute shows only as a flag (`handlers/live.py:41-50,336`), and Session scenes have no audibility model (`live.py:34-38,933-939`).
  - `APP preview.py:50-70` records with no check.
- **How:** RS extends `Sound` with the mute chain (track, group, clip, solo, `muted_via_solo`, `playing_slot_index`). APP and SRV callers call `preflight`.
- **Tests:** FL: muted group child reads silent with the reason; a scene with a muted track; preflight refuses.

**W1.7 Forgiving names (S).**
- **What:**
  - Device lookup falls back to `class_name`/`class_display_name`, so a Simpler renamed after its sample still answers to "KICK / Simpler".
  - Parameter names are normalised (Dry Wet = Dry/Wet = DryWet) and an alias table handles cases like Utility "Gain" → "Output".
  - A single difflib match is accepted with `resolved_as`.
  - `live_set` clamps an out-of-range value (51L → 50L) and adds a note.
  - `clip_slots[4]` is parsed as an index (`lom.py:276-277`), and `label()` falls back to `str(item)`.
- **Why:**
  - Two "no device 'Simpler'" misses on 28.11 (11:40, 11:50).
  - The hand-kept trap table in `.claude/rules/production.md:229-241`.
  - The 12:56 pan failure, and the `display_name` crash at 11:41.
  - 45 `live_set` plus 88 lom calls in one session.
- **How:** RS (`lom.py:34-37,143-190,253-277`).
- **Tests:** FL renamed Simpler, alias, clamp, `[4]` index.

**W1.8 Transport and session switches + `live_handback` (S).**
- **What:** extend `live_transport` with:
  - `back_to_arrangement=True`: `stop_all_clips(0)`, then `back_to_arranger=0`, then check that no `playing_slot_index >= 0`;
  - `launch_quantization="1 Bar"`, `groove_amount=`, `swing_amount=`;
  - `root=`, `scale=`, with scale also shown in the `live_overview` head;
  - `locator="DROP 2"` (jump while stopped and check), `punch`, `count_in`.

  `live_locators(set=[...])` takes a whole list. The Remote Script finishes the queue in the pump before replying, and while playing it waits for stop, so raw callers stop losing markers.

  `live_handback() -> {fixed:[...], left:[...]}`, in order:
  1. stop the transport;
  2. record off, disarm;
  3. unsolo;
  4. remove only the REC/CAND tracks and CANDIDATES scenes our jobs created;
  5. Back to Arrangement;
  6. save.
- **Why:**
  - `_record_refusal` tells you to "Press Back to Arrangement first" with no tool to do it (`dispatch.py:1453-1468`).
  - A pass cut 19 tracks (`feedback_back_to_arrangement_before_recording.md`).
  - 17 raw locator calls on 29.11, with the race noted at `live.py:1160-1194`.
  - Upstream https://github.com/ahujasid/ableton-mcp/commit/3a0c326 (song settings, `jump_to_cue`).
- **How:** RS (`live.py:1042-1077` transport). For handback, reuse `live_record._put_back` (`live_record.py:494`). Guard each property with hasattr.
- **Tests:** FL: transport order of operations; locator list completes in one reply; handback removes only owned objects.

**W1.9 Main-thread, time-sliced browser + cache (M).**
- **What:**
  - `browser_find` runs on the pump as a generator: N nodes per 10 ms tick with a deadline.
  - A per-session index (path, name, kind, **uri**) is built in the background, and searches answer from it instantly.
  - Default roots add `sounds`, `drums` and `samples` (attribute names UNCONFIRMED; probe with hasattr).
  - A search cut off by its deadline says which roots it did not search.
  - `get_track_routing`, `get_project_overview`, `automate_status` and the connection check also move to the main thread.
- **Why:**
  - `dispatch.py:1250-1252` with `__init__.py:481-484` walks Live's browser from the socket thread for up to 4 s.
  - The `sounds` root is missing, so "Basic Organ Bass" (START_NEXT_TRACK step 2) is not found.
  - Index paths (`live.py:1206-1220`) change whenever a pack is added; uri does not.
- **How:** RS, following upstream https://github.com/ahujasid/ableton-mcp/commit/9c9a911 and https://github.com/ahujasid/ableton-mcp/commit/5a5bb73.
- **Tests:** FL with a fake browser tree: time-slice yields; deadline report; uri returned.

**W1.10 `live_set` respects automation (S).**
- **What:** `_prepare` reads `automation_state`. If it is 1 (automated), the write is refused unless `override=True`, and the reply then names the override. The value `"re-enable"` calls `re_enable_automation()`.
- **Why:** tweaking an automated knob silently stops its lane (`live.py:448-450`). `saved_set.py:406-410` and `dj produce ab` already guard this.
- **How:** RS.
- **Tests:** FL with an automated parameter.

**W1.11 Clip ergonomics (M).**
- **What:**
  - `live_clips("delete")` returns `{deleted: []}` on an empty range and accepts `overlap=True`.
  - `to_arrangement` defaults to `skip_muted=True` and accepts `clear=True`.
  - duplicate/move list what they would overwrite and refuse without `overwrite=True` (`live.py:772-801`).
  - A new `live_clips("set", bars|scene, track, clip={gain:"-3 dB", warp_mode, pitch, start, end, loop, launch_mode, legato, color})`, plus `crop`, `double` (duplicate_loop) and `quantize(grid, amount)`.
  - Every clip edit replies with where the clip now sounds, read back through `_sounds`.
  - The bars rule is the same everywhere: say "starts in" or "overlaps" explicitly.
- **Why:**
  - 8 deletes wrapped in try/except on 29.11.
  - Silent overwrites on duplicate.
  - Clip gain, warp and pitch need unguarded lom paths today (`live.py:729,1302-1309`).
  - The 26.11 vocal nightmare: cuts reported as done that Live did not play.
- **How:** RS.
- **Tests:** FL empty delete; overwrite refusal; set + read-back.

**W1.12 `live_focus` + selection hygiene (S).**
- **What:** `live_focus() -> {track, device, parameter:"T / D / P = shown", detail_clip:{bars|scene}, scene}`, each as a target string the other tools accept. `live_load` saves and restores `selected_track` and the selected device (`live.py:1457-1461`).
- **Why:** "this clip" and "the knob I'm on" resolve with no round trip, and the tools stop moving Marc's view.
- **How:** RS, from Song.View (https://docs.cycling74.com/apiref/lom/song_view/).
- **Tests:** FL.

**W1.13 Meters you can trust (S).**
- **What:**
  - Reproduce the "grouped child reads silent" case in `tests/test_meters.py` (emoji group names, filtering in `_only`) and fix it.
  - Self-check: a track with material whose group is loud and which reads silent is reported as "meter unreliable: record it".
  - While playing, switch to `follow` automatically if the playhead is before the bars.
- **Why:**
  - 24.11 and 28-29.11 false "silent" reads.
  - The "stop playback first" failure (`live.py:1543-1546`; `meters.py:150-200`).
  - When meters cannot be trusted, the assistant falls back to slow real-time takes.
- **How:** RS + SRV.
- **Tests:** FL.

**W1.14 Grid check in `live_audit` (S).**
- **What:** per track, report only the problems: arrangement clips that start or end off the bar grid, overlaps, gaps inside a section. In bar notation: "KICK: clip at 49.03 overlaps 49-56".
- **Why:** flams and dropouts from to_arrangement and hand moves are found late in the polish run.
- **How:** RS `audit()`, following upstream https://github.com/ahujasid/ableton-mcp/commit/96e439a (PR #110).
- **Tests:** FL with offset, overlapping and gapped clips.

### Wave 2: new reach (Live 12.3/12.4 APIs, A/B, safe state)

**W2.1 Native device graph (M).**
- **What:**
  - `live_load(track_or_chain, item, at="before:EQ Eight"|"after:…"|index, replace=False)`. Native device names go through `Track/Chain.insert_device(name, index)`, with no browser walk and no selection change. Plug-ins and presets keep the browser path, by uri.
  - `replace=True` sets `browser.hotswap_target` and then `load_item`, keeping chain position and pad note.
  - `live_load(preview="path"|stop)` uses `browser.preview_item` to audition with no track and no undo step.
  - `Song.move_device` reorders.
- **Why:** `live_load` can only append (`live.py:1449-1462`), and `dj produce signature --apply` has to say "drag it there". Insert_device is also the safe way to load stock devices (see the 167 GB kept-rack crash in Wave 3). Marc runs Live 12.4.16 Suite.
- **How:** RS. API docs: https://docs.cycling74.com/apiref/lom/track/, https://docs.cycling74.com/apiref/lom/chain/. Hot-swap and preview follow LiveBridge `docs/TOOLS.md` (https://github.com/valentijnh/livebridge-ableton-mcp). UNCONFIRMED: whether `hotswap_target` accepts a Device from a Remote Script.
- **Tests:** FL `insert_device` fake. LC: Utility at index 0; hot-swap on a scratch Drum Rack pad.

**W2.2 Racks and drum pads in the grammar + `live_drums` (M).**
- **What:**
  - The target grammar reaches `"DRUMS / Drum Rack / Kick / volume|pan|send A|mute|solo|choke|note"` (`chain.mixer_device`, `DrumChain.in_note/choke_group`) and `"… / returns / X / …"`.
  - `live_notes_read/write(pitches=["Hat","Open Hat"] | [42,46])`: replace mode clears only those pitches (today `live.py:712` clears all 128).
  - `live_drums(track, pads=[{name, note, sample, choke, gain}])`, in one undo step: `insert_device("Drum Rack")`, then per pad `insert_chain`, `in_note`, `chain.insert_device("Simpler")`, `replace_sample(path)`.
  - Fallback per pad: a Simpler preset loaded through the browser.
- **Why:** the rule "own drums from the signature kit". The open-hat choke. Editing one voice of a shared drum clip without retyping the others. Names, not pitch 36.
- **How:** RS (`lom.py:142-189`). API docs: https://docs.cycling74.com/apiref/lom/drumchain/, https://docs.cycling74.com/apiref/lom/rackdevice/. UNCONFIRMED: whether `replace_sample` works on an empty inserted Simpler, and whether `in_note` takes effect immediately.
- **Tests:** FL. LC: one 3-pad kit on a scratch set.

**W2.3 `live_ab`: one-call, level-matched A/B of any variant (M).**
- **What:** `live_ab(seat, variants=[{params}|{sample}|{notes|mid}|{preset}|{scene}], bars=4, mode="live"|"phone", log=True) -> {variants:[{id, lufs, gain_applied}], how_to_switch}`.
  - Variants live only in a CANDIDATES scene, or in the device's native A/B slot (`save_preset_to_compare_ab_slot`, `is_using_compare_preset_b`; Live 12.3).
  - Each gets a short take, then a gain-matching Utility.
  - Phone mode extends `preview.py` beyond parameter changes.
  - Marc's pick goes to `marc_ratings.jsonl` with every variant's spec.
  - `dj produce preview --scenes "LINE A, LINE B" --bars 8` is the same engine.
  - The W1.6 preflight runs first.
- **Why:**
  - `preview.py:20-37` (parameter variants only).
  - 57 `live_scenes` and 39 `live_notes_write` calls on 28-29.11, mostly building variants by hand.
  - "A/B each change vs the gated scene, revert on first loss".
  - `sound_design_prior_art.md:102-104`.
- **How:** SRV + APP (record_many takes, the loudness code at `preview.py:44-47`) + RS (A/B slot handler). Device LOM: https://docs.cycling74.com/apiref/lom/device/. UNCONFIRMED: `can_compare_ab` on Serum 2 or Kickstart; Ableton says the A/B slot excludes plug-ins.
- **Tests:** FL scene duplicate + A/B slot fake; TMP loudness matching on fixture WAVs. LC: once on a scratch set.

**W2.4 Snapshots: `live_snapshot / live_diff / live_restore` (M).**
- **What:**
  - `live_snapshot(name)` captures every device parameter (raw and shown, nested racks), mixer, sends, routing, chain order, clip properties and a hash of each clip's notes, to `production/tracks/<slug>/snapshots/<name>.json`.
  - `live_diff(name)` lists changes by target, before → after, in shown units.
  - `live_restore(name, scope="PAD / Operator"|"all")` puts values back as one live_batch, one Cmd+Z, verified by read-back with tolerance.
  - Unexposed plug-in state is listed as "not captured".
- **Why:** "never improvise on a liked state". The TOTL "fixes on a state he loved" could not be undone precisely. It also answers "what did I change since 'it slams'".
- **How:** RS one read command (walks like `_all_devices`, `live.py:284-291`) + SRV diff/restore. Can also snapshot from the saved .als (`saved_set.py:360-516`).
- **Tests:** FL round-trip; TMP .als snapshot.

**W2.5 Note edits by ID + MIDI transforms with preview (M).**
- **What:**
  - `live_notes_write(mode="modify", notes=[{note_id | [bar,beat,pitch], velocity?, start?, length?, probability?}])` uses `apply_note_modifications`, preserving IDs, Marc's probability and velocity deviation.
  - `transform={transpose, scale, quantize, swing, offset, role_offsets:{"Clap":+0.015,"Hat":-0.005}, velocity, articulation, humanize:{seed}}` returns a preview, and `apply=True` writes.
  - `live_groove(name, timing=, random=, velocity=, quantize=, base=)` tunes pool grooves (today only assign or remove, `live.py:752-756`).
- **Why:** pocket work changes existing notes. The remove+add path (`live.py:711-714`) recreates every note in the range. `note_id` is read at `lom.py:356` but never used for writing.
- **How:** RS + SRV. Port pure-Python `midi_preview.py` (MIT) from https://github.com/ahujasid/ableton-mcp/commit/cdcfb11 and the note-ID edit from https://github.com/ahujasid/ableton-mcp/commit/5997624. Feed in `app/core/produce/groove.py` and `drum_feel.py`.
- **Tests:** FL modify keeps IDs; pure unit tests for transforms with a seed.

**W2.6 Identity tokens (M).**
- **What:** reads return an opaque `id` per track, device and clip. `live_set`, `live_batch` jobs and `live_notes_write` accept `expect={target: id}` and refuse with "stale_target: read again" when the name now resolves to a different object. A bounded map (4096 entries) is cleared on reload.
- **Why:** Marc and the assistant edit the same set at the same time. A device inserted between a read and a write makes "EQ Eight#2" hit the wrong device silently.
- **How:** RS, following upstream https://github.com/ahujasid/ableton-mcp/commit/220521e.
- **Tests:** FL rename or insert between read and write.

**W2.7 Real batch preview + owned-creation recovery (M).**
- **What:**
  - Every handler splits into `check()` and `apply()` (live_set already works this way with `_prepare`), so `live_batch(preview=True)` checks all jobs, not just set and notes (`dispatch.py:1300-1317`).
  - `live_locators` inside a batch is refused or waited for before `end_undo_step` (`dispatch.py:1296,1342-1351`).
  - Tracks, scenes or clips created by a command that fails are removed again.
- **Why:** partial batches leave messes, and "one Cmd+Z" is currently overstated.
- **How:** RS, following upstream "recover owned creations" (https://github.com/ahujasid/ableton-mcp/commits/main, 27-28.11).
- **Tests:** FL: a job fails midway, the created objects are gone.

**W2.8 Saved-set round trip in place (M).**
- **What:** `live_automate(saved=True, reopen=True)` runs `live_save`, patches the **same** .als (backup first), reopens it through `osascript open` with "Don't Save", waits for load, then verifies with `live_automation`.
  - Extend `saved_set.py` to arrangement clip envelopes (`<Envelopes>` in ArrangementClip) and clip-edge edits.
  - Refused unless hands-off is off and Marc confirms the reload.
- **Why:**
  - Real-time passes take about 6-30 minutes ("this has been taking 20-30 minutes").
  - The `[auto]` second set plus a later `dj produce fold` (commit 760634e; START_NEXT_TRACK step 10).
  - The Live API refuses arrangement clip envelopes (`saved_set.py:3-5`; `.claude/rules/production.md:246-262`).
- **How:** ALS + SRV (osascript).
- **Tests:** TMP .als patch/parse round trip. LC: reopen on a scratch set.

**W2.9 Serum 2 / VST3 parameters via generated plug-in racks (M, gated).**
- **What:** `live_plugin_expose(track, plugin="Serum 2", params=["Filter 1 Cutoff","Env 1 Decay",…≤128], macros={})` writes an Instrument Rack `.adg` whose `<PluginParameterSettings>` lists VST3 ParamIDs, from a shipped map (`serum2_vst3.json`) or from `moduleinfo.json`, into the User Library. It then loads it through `live_load` and polls the browser index.
  - After that, `live_set`, `live_automate` and `live_track` see Serum knobs by name.
  - `live_plugin_param_map(plugin)` lists what can be exposed.
- **Why:** Serum 2 is the main synth and it exposes 0 of its 2623 parameters until Configure. `app/core/produce/vst_host.py:3-4` gives up on this.
- **How:** SRV writes the XML. Adopt LiveBridge `plugin_racks_lib.py` and `plugin_maps/` (MIT): https://github.com/valentijnh/livebridge-ableton-mcp, `docs/PLUGIN_RACKS.md`.
  - **Gate:** the W3.3 safe-open check, a size limit, a scratch-set load under the `live_memory` guard (`MCP_Server/live_memory.py`) and memory monitoring during the load. Never load a generated rack in Marc's set before it has opened cleanly on a scratch set (`project_kept_rack_blew_up_live.md`).
- **Tests:** TMP XML schema test against a rack Live itself wrote. LC: scratch set, 8 parameters.

**W2.10 Plug-in presets in the groove (S).**
- **What:** `live_preset("KEYS / Nexus", action="list"|"next"|"prev"|"set", name|index, open_editor=True)` through `PluginDevice.presets`, `selected_preset_index`, `is_editor_open`. Each keep is logged.
- **Why:** "Explore in the plugin": Marc browses himself ("the nexus one slams"). The assistant handles the window, filtering and the log.
- **How:** RS. API: https://docs.cycling74.com/apiref/lom/plugindevice/. UNCONFIRMED: how many programs VST3/AU plug-ins expose. If only one, the tool says so and only opens the editor.
- **Tests:** FL. LC: read-only list on Nexus.

**W2.11 Take lanes for candidates (M).**
- **What:** `live_takes(track, action="list"|"create"|"load", name=, file=|notes=, bar=)`. `live_notes_write` and `live_load(bar=)` accept `lane=`. The main (gated) lane is never written.
- **Why:** alternatives in place, with no CAND tracks or scenes to clean up (`live.py:202-206,218-219`).
- **How:** RS. API: https://docs.cycling74.com/apiref/lom/takelane/; Live 12.2 release notes. UNCONFIRMED: comp selection via the LOM; fall back to solo/mute.
- **Tests:** FL. LC.

**W2.12 New set and Save As (M).**
- **What:**
  - `live_new_set(title, template)` creates `Projects/Active/YYYY-MM-DD — Title Project/YYYY-MM-DD — Title.als` (no nesting; the naming rule in `live_projects.py`), opens it with `open -a`, and confirms that the track names match the template.
  - `live_save(as_path=)` drives Save As through System Events and confirms by mtime.
- **Why:** "its called idea 1 in renders" (28.11 00:14). The nested Stank Face project (`stank-face/README.md:7`).
- **How:** SRV (filesystem + GUI scripting). Refused in hands-off mode.
- **Tests:** TMP layout. LC.

**W2.13 Export around Marc (S).**
- **What:**
  - `live_export_prep()` sets the loop/selection START→END+1, runs preflight, saves, and prints the export brief (Normalize OFF).
  - A SRV watcher on the export and `Brand/Renders` folders runs `dj produce gates` and `hear` on a new WAV within seconds and flags exactly 0.00 dBFS as the Normalize-was-on tell.
- **Why:** a 7-minute take just to read 3 levels. The Normalize mistake (`docs/learnings/2026-11-27-turn-off-the-lights.md:64,66`). "Marc exports" is the rule (`START_NEXT_TRACK.md:44-45`).
- **How:** RS lom sets + SRV watcher (offline; Live untouched).
- **Tests:** TMP: drop a fixture WAV and get a gates report.

**W2.14 Simpler slicing + `live_chop` (M).**
- **What:**
  - `live_simpler` gains `slices=[…]|style=`, `crop`, `reverse`, `warp_as=`.
  - `live_chop(source="VOX@97"|file, key="Gm", n=24)` slices offline with librosa (5 ms fades, pitch-named, in scale), builds the Drum Rack through W2.2, writes a starter pattern into the kick/clap gaps, and adds a return send at about -9 dB.
  - Only when Marc asks for chops (TOTL: "whole phrases; chops only when asked").
- **Why:** about 6 manual steps per round (`docs/knowledge/vocal_creation_tools.md:26-49`).
- **How:** APP (offline) + RS. API: https://docs.cycling74.com/apiref/lom/sample/.
- **Tests:** TMP slicer on a fixture WAV; FL rack build.

**W2.15 MCP protocol niceties (S).**
- **What:** `ctx.report_progress` on meters, automate and record jobs instead of the agent polling `live_automate_status`. Read-only `live://overview` and `live://track/{name}` resources.
- **Why:** fewer turns; no `report_progress` or `@mcp.resource` in `MCP_Server` today.
- **How:** SRV, in the style of LiveMCP: https://github.com/alaarab/livemcp.
- **Tests:** FL with a fake ctx.

**W2.x Device guides (done 29.11.2026).**
- **What:** `live_device_guide(device, role=None)` returns `docs/devices/<device>.md`, or one role's recipe and the device's pitfalls; with no device it lists the ~43 stock devices covered.
- **Why:** on 29.11 Arpeggiator and Erosion were set by guesswork ("if you don't have basic understanding of plugins and how to use them it's not going to work", Marc). The same evening `live_set` mapped `"1/16"` on Arpeggiator Synced Rate to 1/128: stepped menus Live does not call quantized are now matched by their shown text at every step.
- **Next:** when a device is read with `live_track`, add its parameters to `docs/devices/_sources/live12_params.json` and clear the guide's UNCONFIRMED names; add a guide for every new stock device a track uses.

### Wave 3: ears, sound identity, composition-scale tools (L)

**W3.1 Mac White Ears: an M4L meter + capture device (L).**
- **What:** one `.amxd` placed last on a bus or the master.
  - `gen~` computes BS.1770 momentary/short-term LUFS, peak, crest, 8 bands, M/S, correlation and width below 120 Hz every 100 ms.
  - `node.script` keeps the last 60 s and serves it on localhost (JSON lines plus a token file).
  - `sfrecord~` captures post-fader at the same epoch on several devices.
  - `live.remote~` auditions a sweep with no undo step and no automation.
- **Tools:**
  - `live_listen(targets=["🎸 BASS","PRE-MSTR"], bars="49-56") -> {per target: lufs_m, lufs_s, peak, bands, width}`;
  - `live_capture(targets, bars) -> wavs`;
  - `live_sweep(target, from, to, bars)`.
- **Why:**
  - `meters.py:8-13`: "None of them is LUFS or RMS".
  - `record_many` changes the set (quantization, loop, RESAMPLE track, refused while Session plays; `live_record.py:33-70`) and is pre-fader.
  - "Speed in Live work" and "compare levels post-fader".
- **How:** M4L device + SRV TCP client (bypasses the Remote Script, so a busy main thread never blocks it). Reuse the `hear`/`gates` DSP for parity. Keep `record_many` as the reference until the device's takes match it.
- **Models:** LiveBridge Engine https://github.com/valentijnh/livebridge-ableton-mcp/blob/main/docs/ENGINE.md; bschoepke Agent Audio Tap https://github.com/bschoepke/ableton-live-mcp; LivePilot analyzer https://github.com/dreamrec/LivePilot.
- **Tests:** TMP: LUFS parity on fixture files fed through the gen~ math, offline. LC: A/B against a `record_many` take.

**W3.2 `live_steer`: sound design by feel words on native devices (L).**
- **What:** `live_steer("BASS / Operator", "warmer"|"rounder"|"more bite", n=3)` takes a per-class move table (JSON: `{class: {word: [[param, relative step]]}}`, seeded from `sound_design_prior_art.md` §3), builds 3 one-step variants and presents them through `live_ab`. Timbre measures only confirm the direction, never rank. `live_move(id)` applies `production/learning/moves.jsonl` rows and logs verdicts (`app/core/produce/move_catalog.py`).
- **Why:** ranking presets by distance gave 0 usable sounds out of 5 (`feedback_no_preset_ranking_by_numbers.md`). Marc speaks feel and picks by ear.
- **How:** SRV + APP on top of W2.3. Native devices only.
- **Tests:** unit tests on the move table; FL variant generation.

**W3.3 Our own instruments: `.adv`/`.adg` from the saved set with a safe-open check (M/L).**
- **What:** `dj produce keep` extends to native instrument presets and instrument racks, with samples collected. The safe-open check:
  - structural diff against a preset Live itself wrote for that class;
  - size and element limits;
  - a scratch-track load under `live_memory`;
  - parameter read-back against the saved set.

  Then build the recipe start points (M1 organ bass, FM garage bass, reese, organ stab) as "Mac White" presets.
- **Why:** "give me something we already use that worked". `keep.py:1-14,32-33` refuses instruments. The 167 GB crash. W2.9 depends on this checker.
- **How:** APP offline + LC check.
- **Tests:** TMP structural diff on fixtures.

**W3.4 `live_arrange` from a section table (L).**
- **What:** `live_arrange(table=[{from_bar, bars, name, parts|scene, enter:{part:{fade:N, filter:N}}, breath, gap}], preview=True)`.
  - It validates the knowledge rules: START at bar 5, no repeated neighbouring 8-bar blocks, a breath every 16-32 bars with varying lengths, fade and filter entries, breaks made by parts leaving.
  - preview lists every clip copy, locator and lane.
  - `preview=False` runs one live_batch plus one saved-mode automate (W2.8).
- **Why:** arranging is the biggest rework area (`START_NEXT_TRACK.md:24-27,62-66`). `arrange.py:17-40` is hard-coded.
- **How:** SRV composition with pure-Python validation.
- **Tests:** unit tests on the validator; FL on the batch.

**W3.5 Change journal + `since` reads (M).**
- **What:** `live_overview(since=token)` returns only what changed (per-object hashes, ETag style). RS listeners (names, devices, clip lists, mixer, `Clip.start_time`) append to a bounded journal. `live_changes()` returns entries like "BASS volume -3 dB 14:02, clip X deleted".
- **Why:** "read decisions first / don't reopen settled picks". A full overview of a 40-track set costs a lot of tokens.
- **How:** RS. Listener callbacks only append, and are re-attached on load and reload. Models: https://github.com/leolabs/ableton-js, https://github.com/ideoforms/AbletonOSC.
- **Tests:** FL listener fakes.
- **13.12.2026, the first half done without listeners:** `live_changes` and live_overview's `changed_since_last_read`
  diff a stored snapshot (one `live_snapshot` read) against the previous read; `live_seats` maps the seats. No
  timestamps or `since` tokens yet.

**W3.6 Our own MIDI Tools: an M4L Generator/Transformation (L).**
- **What:** a v8 `live.miditool.in/out` device reads patterns from a JSON file that `dj produce` writes (bass off the kick, off-16th chord, garage swing), seeded. Marc presses Apply in Clip View and browses the variations himself.
- **Why:** "Explore in the plugin", "feeling is his". It does not depend on the socket.
- **How:** M4L (https://docs.cycling74.com/reference/live.miditool.in).
- **Tests:** TMP pattern JSON. LC.

**W3.7 Retire the legacy index layer (L).**
- **What:** move `app/core/produce/harvest.py:261-301` onto `live_*` tools. Put the roughly 40 index commands (`dispatch.py:965-1180`) and the legacy module set behind a deprecation log, then remove them once a grep of app/ and cli/ finds no callers. Drop the legacy sleeps in `connection.py:92-116`.
- **Why:** two addressing models invite wrong-track writes.
- **Tests:** FL plus grep gates.

**W3.8 Spikes (S each, research only):**
- Link Audio receiver (Live 12.4) as capture without changing the set: https://github.com/Ableton/link (GPLv2/proprietary licence check).
- macOS process-tap master capture (upstream issue #102): https://github.com/ahujasid/ableton-mcp/issues/102.
- Offline LOM and manual full-text index (`search_docs`, as in LiveMCP), so "can 12.4 do X" is answered against the right version.

---

## 3. Adopt from upstream and peers, and what not to adopt

**Adopt (cherry-pick into our handler layout).** Upstream keeps everything in a monolithic `__init__.py`, so we port the ideas rather than rebasing. Upstream is MIT; check our LICENSE before copying any code verbatim.

| Source | What we take | Where |
|---|---|---|
| upstream https://github.com/ahujasid/ableton-mcp/commit/7e90cd6 + 70145e8 | byte framing, buffer cap, close on error, tests | W0.1 |
| upstream 4e5798e | one undo step per mutating command; undo/redo/state | W1.4 |
| upstream 7b6d613, `docs/integration-safety.md` | fail-closed policy file, delete off by default | W1.3 |
| upstream `script_handshake.py`, 423855e; whybothercoding `build_id` (https://github.com/whybothercoding/ableton-mcp-server) | build/version handshake | W1.5 |
| upstream 9c9a911, 5a5bb73 | everything on the main thread; bounded, yielding browser search | W1.9 |
| upstream 96e439a (PR #110) | arrangement grid check | W1.14 |
| upstream 3a0c326 (PR #155) | song settings, `jump_to_cue` | W1.8 |
| upstream 5997624, cdcfb11 (`midi_preview.py`, PR #146) | note-ID edits; pure MIDI transforms with preview | W2.5 |
| upstream 220521e | identity tokens, rollback reporting | W2.6, W2.7 |
| upstream "recover owned creations" (27-28.11) | removing what a failed command created | W2.7 |
| upstream PRs #112, #155 | device/chain/pad graph editing | W2.1, W2.2 |
| LiveBridge https://github.com/valentijnh/livebridge-ableton-mcp (MIT) | plug-in rack generator + ParamID maps; browser preview/hotswap; Engine meter design | W2.9, W2.1, W3.1 |
| bschoepke https://github.com/bschoepke/ableton-live-mcp | in-chain Agent Audio Tap idea | W3.1 |
| LivePilot https://github.com/dreamrec/LivePilot | take-lane, device A/B and MIDI Tool feature shapes (not code) | W2.3, W2.11, W3.6 |
| LiveMCP https://github.com/alaarab/livemcp | stale-install check, `live://` resources, `search_docs` | W1.5, W2.15, W3.8 |
| ableton-js / AbletonOSC | ETag hashes, listener journal | W3.5 |

**Do not adopt:**
- **Upstream Supabase telemetry and dataset tools** (`submit_intent`, `prefer_candidate` and `record_audition` uploads, `server.py` around lines 1462-1640). Marc's verdicts stay local in `marc_ratings.jsonl`. Copy the shape only.
- **Upstream "ears" offline analysis** (`MCP_Server/audio.py`, e14eade). `dj produce hear` and `gates` already do this, and are tuned to Marc.
- **BlackHole Multi-Output capture as the default.** It changes Live's audio output under Marc. At most an opt-in for when he is away.
- **LivePilot `set_arrangement_automation`** (writing envelope points into arrangement clips). Our own measurement shows Live refuses it (`saved_set.py:3-5`). Do not spend a session on it.
- **LivePilot's breadth (474 tools).** It goes against "one call per intent". We add verbs to existing tools wherever possible.
- **Ranking presets by timbre distance**, from any project. It failed 0/5 here.
- **Index-addressed tool signatures** from upstream or Ableton-MCP-extended (whose automation is flagged as buggy). Ableton-copilot-mcp, the Bitwig MCPs and the Reaper MCPs have nothing to adopt.
- **A full upstream rebase.** Their monolithic `__init__.py` would undo our hot-reloadable handlers.

---

## 4. What the Live API cannot do, and the best workaround

| Cannot | Best workaround |
|---|---|
| Save / Save As / new set | `live_save` via osascript Cmd+S, verified by `song.file_path` mtime (W1.1). Save As via System Events. New set = copy the template into the right layout plus `open -a` (W2.12). |
| Freeze / flatten | No setter exists (Track LOM). Marc does Cmd+Opt+F, or a GUI menu click via System Events plus polling `is_frozen`, only when Marc is away. Remove the fake stubs (W0.3). |
| Export / offline render | Marc exports. `live_export_prep` before and the gates/hear watcher after (W2.13). A real-time bounce only when he is away. |
| Envelopes on arrangement clips; Session envelopes do not survive to_arrangement | Saved-.als route, patched and reopened in place (W2.8). Real time only for verification takes. |
| Move a track into a group afterwards | `live_tracks move` (8.12.2026): rebuilt inside the group, every copied property read back, the original deleted only when all read the same; stock audio effects only. A track with an instrument, plug-in, rack or automation is refused: Marc drags it, or an .als edit with Live closed. New tracks: create inside the group (`live_tracks create in_group=`). Audit "outside its role group". |
| Shorten or split an arrangement clip | Try `Clip.crop` plus duplicate of a looped region (UNCONFIRMED). Otherwise the clip edges in the .als (W2.8). Always read back with `_sounds`. |
| Serum 2 / VST3 parameters before Configure | Generated plug-in rack with `PluginParameterSettings` (W2.9). Headless VST2 host offline for preset shortlists (`vst_host.py`). |
| Save plug-in presets (opaque state blob) | Marc saves in the plug-in, or Live's Save Preset via GUI. Native instruments via `.adv` from the saved set with the safe-open check (W3.3). |
| `insert_device` for plug-ins and M4L | Browser load by uri, main-thread time-sliced (W1.9), under the memory guard. |
| A/B slot for plug-ins | Scene-based `live_ab` variants (W2.3). |
| Choosing the comped take lane | Solo/mute lanes, or Marc switches (UNCONFIRMED). |
| Real audio levels and spectrum (meters are a smoothed peak, not LUFS; `record_many` is pre-fader) | M4L Ears device (W3.1). Until then, `record_many` plus `hear`; answer from known data (clip gains, file LUFS, old takes) first. |
| Reading automation lane values live | Saved-set reader (`live_automation`), which says "unsaved" when the set changed after the save. |
| Locators while playing | Queue until the transport stops, or cue points via the .als (W1.8). |

---

## 5. Risks and safety rules

**Risks:**
- **Live crash or memory blow-up** from loading generated or kept racks (the 167 GB event), from LOM reads off the main thread (browser_find today), or from listener leaks (W3.5).
- **Interfering with Marc:** transport starts during his export, selection changes, set reopens (W2.8, W2.12), GUI scripting stealing focus (live_save brings Live to the front).
- **Silent wrong target** after his edits between a read and a write (fixed by W2.6).
- **Protocol desync** on large or Unicode payloads (fixed by W0.1).
- **Stale deploy:** `__init__.py` changes are not live until a restart (fixed by W1.5).
- **Undo pollution:** many Cmd+Z per call (fixed by W1.4), or automate passes cutting clips across 19 tracks.

**Rules every new tool must follow (put these in the PR checklist):**
1. **Declare a category and the `writes` flag** in the registry. The policy file (W1.3) gates it, and with no file, delete-class actions are off.
2. **Respect hands-off.** In `read_only` mode, no transport, record, fire, meter take, reopen or GUI keystroke. Reads stay allowed.
3. **Take the lease** for any write or playback. Never two Live jobs at once. No subagent gets Live write access.
4. **Main thread only.** Long work is time-sliced on the pump (≤10 ms per tick) with a deadline, and the reply says what was not done.
5. **No default indices.** Name-addressed. Ambiguous or missing targets error with the names that exist. Accept `expect=` identity tokens.
6. **One Cmd+Z, balanced on failure.** Remove what the call created when it fails.
7. **Read back and report what is heard** (W1.6 preflight before any A/B, record or measure). Never report "done" for a pending job.
8. **Never write the gated or main material.** Variants go to CANDIDATES scenes, take lanes or the A/B slot. Settled picks are not reopened.
9. **Leave Live as found:** selection, view, quantization, loop and Back to Arrangement are restored. Owned temporary tracks and scenes are removed. `live_handback` is the end-of-job call.
10. **Generated presets or racks** load only after the safe-open check, on a scratch set first, under the `live_memory` guard.
11. **GUI scripting and set reopen** require hands-off off plus an explicit confirmation, and are verified on disk afterwards.
12. **Build and verify off Marc's session.** FL tests first. LC only on a scratch set when Marc is not in Live. A change to `__init__.py` ships only in a scheduled restart bundle.

**Order of build:**
1. W0 (one restart).
2. W1.2-W1.5 (they make every later item safe and visible to all callers).
3. W1.6-W1.14.
4. W2.1/W2.2 (the device graph unlocks W2.3, W2.9, W2.14).
5. W2.3-W2.8.
6. W2.9 after W3.3's checker.
7. Wave 3.

---

# Critique (read before building each item)

Skeptical review of the Ableton MCP roadmap. I read the code, ran read-only `gh` calls against upstream, and checked the Cycling '74 LOM docs. Nothing was sent to Live and no git state changed. One breach of the no-files rule: I downloaded upstream's Remote Script to `/tmp/upstream_review_ro/up_init.py` to grep it. It is scratch and can be deleted.

Paths below are relative to `production/ableton-mcp/` (RS = `AbletonMCP_Remote_Script/`) unless they start with `app/`.

## 1. Feasibility claims that are wrong, overstated or unverified

**A. The W1 safety items do not cover the legacy commands without the restart.**
- `__init__.py:_process_command` handles the hard-wired commands before it ever reaches `dispatch`:
  - read-only legacy `elif`s at `__init__.py:217-315` (all with `track_index` defaulting to 0);
  - `MODIFYING_COMMANDS` such as `fire_clip`, `start_playback`, `delete_track`, `set_track_mute` at `__init__.py:414-442`;
  - `dispatch.is_known` is consulted only at `__init__.py:447`.
- So a policy gate in `dispatch.execute` (W1.3), undo wrapping in `dispatch` (W1.4) and dispatch-side timeouts (W1.2c) all miss every legacy write. Legacy writes also keep their hard 10 s wait at `__init__.py:431`.
- **Fix:** make W0.4 mandatory, not optional. At minimum, the restart bundle adds a first line in `_process_command`: `handlers.dispatch.gate(command_type, params, client_id)`. The gate itself stays hot-reloadable.

**B. `lom_get/lom_set/lom_call/lom_batch` cannot carry one category each** (`dispatch.py:1162-1180`).
- The 134 raw heredocs on 28-29.11 went through these. `lom_call` can reach `start_playing`, `delete_track` or `create_midi_track`.
- **Fix:** W1.3 and W1.4 classify `lom_call` and `lom_set` by the target method or attribute: playback, delete, structure, else "edit". Anything unknown is refused in `read_only`. `lom_batch` is classified as the union of its ops.

**C. W1.3's lease sits in the wrong place.** An `fcntl` lock in `connection.py` binds only Python callers of that module and breaks Principle 7.
- The Remote Script does not know which socket a command came from, because `_handle_client` is in `__init__.py:142`.
- **Fix:** the restart bundle passes a per-connection `client_id` into the gate. The lease is held in the Remote Script: one writing connection at a time, expiring after N seconds idle.

**D. W1.5 cannot hash the loaded `__init__.py` from a handler.** `deploy.sh` overwrites the file on disk, so reading it reports the new code, not the code that is running.
- **Fix:** put a module constant `BUILD_ID` into `__init__.py` in the W0 bundle, and `script_info` reports that constant.
- **Wrong citation:** `423855e` is "Install Remote Script into User Library". `script_handshake.py` came in `e0a008e`: https://github.com/ahujasid/ableton-mcp/commit/e0a008e
- **Missing half:** the MCP server process going stale. This session has no `live_save` because the server process predates #39. Add: the server records the git hash of its own code at start, and `live_overview`'s head warns "MCP server is older than the repo; reconnect /mcp".

**E. W0.3 needs no restart and is low priority.**
- `freeze_track`, `unfreeze_track` and `export_track_audio` are routed to `handlers.audio.*` (`__init__.py:856-866`), which hot-reloads.
- `audio.py:741-742` already raises "Freeze not available" when `track.freeze` is missing.
- **Fix:** change the handler bodies in Wave 1 so they refuse with the Cmd+Opt+F message, and take W0.3 out of the restart bundle.

**F. W1.1 is right, and its fix is a one-line SRV change.**
- `tools/live.py:336` does `import live_save`, but `uv run ableton-mcp-macwhite` (in `.mcp.json`) has only the package on `sys.path`.
- Also: Cmd+S on a never-saved set leaves a modal Save As dialog open in Live (`live_save.py:56-58`).
- **Fix:** detect an empty `song.file_path` before sending the keystroke and refuse.

**G. W1.2e misreads the failure.** Without a reply, the socket thread does time out, but the timing is wrong.
- `pump.py:21` drops a task after `STALE_S` = 9 s, while `dispatch.timeout` gives LONG jobs 60 s (`dispatch.py:1398-1404`).
- So a long job queued behind another long job is dropped at 9 s. The caller then waits 60 s and is told "Live took longer… may still be finishing it" (`__init__.py:470-473`), when the job never ran.
- **Fix:** give each queued task its own deadline equal to `timeout(cmd) - 1`, and when a task is dropped, put a "dropped unrun" error on its response queue.

**H. W1.6 is already mostly built. It is S, not M.**
- `live.py:133-221` (`Sound`) already models track mute, group mute, `muted_via_solo`, clip mute, note mute, input routing and Post Mixer sources.
- `overview` already lists the audible tracks per section as `sections[].playing` (`live.py:344-351`). The assistant read `flags` instead.
- Real gaps:
  - Session override (`playing_slot_index >= 0` / `back_to_arranger`), which today is checked only in `dispatch.py:1459-1462`;
  - tracks at `-inf` volume, an instrument switched off, or output set to Sends Only or no output;
  - arbitrary bars, not just locator sections;
  - Session scenes.
- The preflight that matters is in APP, not RS: `preview.py:50-70` and `record_many` (`app/core/produce/live_record.py:379`).
- **Add a null-test backstop in `preview.render`:** if a variant's take matches A within the take noise (≈0.3 LU per `ab.py:13-15`), refuse with "B sounds like A: the changed part is not heard".

**I. W1.7: parsing `clip_slots[4]` as an index is unsafe.**
- `lom.parse_path` (`lom.py:255-290`) treats brackets as names on purpose. A track named "808" or "2" would then hit the wrong track.
- **Fix:** keep brackets as names. On a miss, when the key is digits and the items have no `name` attribute (clip_slots), error with "positions are `.4`".
- Also do not auto-accept a single difflib match for writes; keep that for reads only. For writes, allow exact, case-insensitive, or `class_display_name` when only one device has that class.

**J. W1.8 locators: "waits for stop, then lands" would move Marc's playhead.**
- `_next_locator` sets `song.current_song_time = beat` and never puts it back (`live.py:1155`).
- **Fix:** keep refusing while playing (`live.py:1191-1192`) and restore the playhead after the queue drains.
- **Name fix:** Song has no `jump_to_cue`. Use `CuePoint.jump()` (https://docs.cycling74.com/apiref/lom/song/ lists only `jump_to_next_cue` / `jump_to_prev_cue`).
- **Overstated "no tool for Back to Arrangement":** five APP call sites already do `lom_set back_to_arranger` (`preview.py:57`, `bounce.py:50`, `arrange.py:153`, `grmeter.py:51`, `live_record.py:233,516`). W1.8 should consolidate those, not invent a new path.

**K. W1.9 cannot block.** A handler that runs across ticks cannot hold its reply, because the socket thread gets its answer only when `execute` returns (`__init__.py:451-466`).
- **Fix:** without a restart, use the start/status job pattern (as `live_meters` does) plus an index built only on idle ticks while the transport is stopped. A blocking deferred reply needs the W0 bundle (upstream `5d4f476`, which the roadmap does not cite: https://github.com/ahujasid/ableton-mcp/commit/5d4f476).
- The roots are not UNCONFIRMED: `browser.py:38-43,162-165` already uses `app.browser.sounds`, `drums` and `samples`. `FIND_ROOTS` (`live.py:1202`) just leaves them out.

**L. W1.4 needs a stated scope.**
- Upstream wraps every mutating command, deferred completion included (`4e5798e`; its `_execute_command`).
- In our fork:
  - `_live_batch` already opens its own undo step (`dispatch.py:1342`) and calls registry handlers directly, so the wrapper must sit in `execute` only;
  - multi-tick jobs (locators, meters, automate, `live_load`) close their undo step before Live does the work;
  - `record_many` makes about 10 separate `lom_set` undo entries per pass (`live_record.py:446-455`).
- **Fix:** add `writes` and `deferred` flags. Deferred jobs end their undo step when they complete, which needs the W0 hook.

**M. W2.3 scene variants: the recorder path is unspecified.**
- `record_many` records Session slots of temporary REC tracks while the *arrangement* plays (`live_record.py:440-466`). The recorder refuses a take while a track plays Session (`live_record.py:121-122`, `bounce.py:7-9`).
- **Fix:** add a `record_many(scene=)` mode that fires the scene and the REC slots in one `lom_batch` (same trick as `live_record.py:53-55`), with the Session check inverted.
- Build W2.3 on `app/core/produce/ab.py` (reference recorded twice for take noise, automated parameters refused), not only on `preview.py`.

**N. W2.9 loses Marc's patch.** A generated rack with a new Serum 2 loads the init state.
- **Fix:** copy the existing `PluginDevice` XML, including its state buffer, out of the saved .als, or add `PluginParameterSettings` to that device in the saved set and reopen (W2.8 route). Null-test the result against the original before swapping.

**O. W2.11: take-lane clips are not heard until comped,** and the LOM has no comp selection (https://docs.cycling74.com/apiref/lom/takelane/).
- **Fix:** take lanes are storage only. Auditioning stays on CANDIDATES scenes through W2.3.

**P. W2.8 and W2.12 (reopen or open a set).**
- `__init__.py:80` caches `self._song`.
- UNCONFIRMED whether Live re-instantiates control surfaces on set load. Check Log.txt from the 27.11 `[auto]` open.
- Either way, the socket resets and the pump, identity map and journal are lost. The tools must wait for a fresh `script_info` before replying.
- A reload also wipes Marc's undo history. That cost belongs in the confirm prompt.

**Q. W3.1: an M4L device on a track is pre-fader,** so `sfrecord~` on that track cannot capture post-fader.
- **Fix:** capture on a group, return or master. Otherwise apply the track's mixer gain read via `live.object`, or keep the Post Mixer REC-track route.

**R. W2.6 performance.** Upstream's identity map is a linear `==` scan (`_identity_for`). A 4096-entry scan on every read of a 40-track set crosses into Live thousands of times.
- **Fix:** probe for `_live_ptr` and use it as a dict key (UNCONFIRMED), falling back to `==`.

**S. W2.14 is mostly native and S.** The friction item "Simpler slicing parameters are not exposed" is a tool gap, not an API gap.
- The LOM has `Sample.slicing_style`, `slicing_sensitivity`, `slicing_beat_division`, `slicing_region_count`, `slices`, `insert_slice`, `move_slice`, `remove_slice`, `clear_slices` and `reset_slices`, plus `SimplerDevice.crop`, `reverse`, `warp_as`, `warp_double` and `warp_half` (https://docs.cycling74.com/apiref/lom/sample/, https://docs.cycling74.com/apiref/lom/simplerdevice/).
- What does not exist: slice-to-Drum-Rack and per-slice gain or pitch. Those need W2.2.

**T. Smaller corrections.**
- W2.2 "replace only those pitches" is S: it is `remove_notes_extended(pitch, 1, …)` at `live.py:711-712`. `insert_chain` and `DrumChain.in_note` are Live 12.3+, which is confirmed in the docs, so the UNCONFIRMED tag on `in_note` can go.
- W2.15 `report_progress` is cosmetic. Claude Code does not act on it. Principle 2 means tools wait until the job is done; put that in W1.2.
- The roadmap's "check our LICENSE": the fork is MIT (`pyproject.toml:13`), so this is settled.

## 2. Missing frictions and capabilities

1. **Flatten without freeze, for Suno Bridge.** `live_flatten(track, bars)` = `record_many` Post FX, place the audio with `_load_audio(bar=)` on a new track in the same group, then mute the source. Every part exists today. The roadmap only says "Marc freezes".
2. **Pitch-path audit ("verify what Live plays").** `live_track` and the W1.6 heard reply should list MIDI effects (Chord, Pitch, Scale, Arpeggiator) and instrument transpose per track ("notes pass Chord +7, Pitch -12"). This is the 19.11 all-night failure, and it is S in RS.
3. **Set identity guard.** Every write accepts `expect_set=<song.file_path>`, so a write never lands in a set Marc just switched to (the template-copy case). This is S and belongs in Wave 1, ahead of the per-object tokens.
4. **Tracks created outside their group through raw `lom_call create_*_track`.** Only §4 of the roadmap mentions it. Add to W1.7:
   - `lom_call create_*_track` checks the neighbour's group and refuses or warns;
   - `live_audit` reports tracks outside the role group from `conventions.py`;
   - `INSTRUCTIONS` names `in_group`, which was the discovery miss.
5. **Framing of pipelined commands.** W0.1 must also handle two commands in one `recv`: use `json.JSONDecoder().raw_decode` and keep the remainder. Today `json.loads(buffer)` fails with "Extra data" and loops forever (`__init__.py:163-167`).
6. **APP index addressing during recording.** `record_many` creates and deletes tracks by index (`tracks.{n}`, `live_record.py:446-451`) while Marc may be adding tracks. Move it onto names and identity in W2, not W3.7.
7. **Upstream commits the roadmap does not cite:**
   - `50ef690` (response timeouts, close failed connections) for W1.2d;
   - `6967f4f` (routing preflight plus restore of dependent channels) for `live_set` routing;
   - `0efc3c2` (unit-aware mixer displays);
   - `71b8a47` (identity-guarded track, scene and clip structure edits);
   - `d66de38` (the "recover owned creations" commit that W2.7 cites only vaguely).

   All at https://github.com/ahujasid/ableton-mcp/commits/main. `9b32ab4` covers Simpler voices, retrigger and playback_mode only, with no slicing, so there is nothing to take for W2.14.
8. **Rack macro variations** (`store_variation`, `selected_variation_index`, Live 11+, https://docs.cycling74.com/apiref/lom/rackdevice/) as a native A/B for Instrument Racks. They also work where the device A/B slot excludes plug-ins.

## 3. Ordering

- **Do now, with no Live restart:** the W1.1 import fix plus an MCP server reconnect, then W1.6 as a thin wrapper over `Sound`. Today W1.6, the top friction, sits behind W0 and W1.2-W1.5 in the build order.
- **Move from Wave 2 to Wave 1:**
  - W2.12 new set from template: filesystem only, and it is START_NEXT_TRACK step 1;
  - W2.13 export watcher: offline;
  - native Simpler slicing (point 1.S);
  - the scene-variant part of W2.3, after W1.6.
- **W0 bundle:** gate hook with `client_id`, `BUILD_ID`, W0.1 including the pipelining fix, W0.2, and the deferred-reply hook. W0.4 becomes mandatory and W0.3 leaves the bundle. W0 must not block Wave 1: every handler-side item ships now.
- **Before W1.7's fuzzy matching ships:** the set guard from point 2.3, and no auto-accepted fuzzy matches on writes.
- **Drop W2.15's progress reporting;** fold blocking waits into W1.2.
- **Move `record_many` off index paths** in W2 (point 2.6).
