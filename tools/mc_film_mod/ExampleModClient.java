package com.example.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.server.IntegratedServer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.File;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;

/**
 * The film mod. It opens the world "film" by itself, then takes the jobs in film/jobs, oldest first:
 * a list of frames, each with commands to run, a camera pose and a picture to save.
 * Nobody plays: the camera is set by the job, frame by frame.
 */
public class ExampleModClient implements ClientModInitializer {
	static final Logger LOG = LoggerFactory.getLogger("film");
	JsonArray frames;
	File outDir;
	File jobFile;
	int index, wait, ticks, menuTicks;
	String phase = "idle";
	boolean opened, hasCam, hudHidden, jumped;
	int waited, drawnAt;
	volatile int drawn;
	final java.util.concurrent.atomic.AtomicInteger open = new java.util.concurrent.atomic.AtomicInteger();
	/** Pictures are written to the disk beside the filming: the next one is set up while the last ones are saved. */
	final java.util.concurrent.ExecutorService savers = java.util.concurrent.Executors.newFixedThreadPool(4);
	final java.util.concurrent.atomic.AtomicInteger saving = new java.util.concurrent.atomic.AtomicInteger();
	boolean more;
	volatile String shotError;
	double cx, cy, cz;
	float cyaw, cpitch;

	@Override
	public void onInitializeClient() {
		ClientTickEvents.END_CLIENT_TICK.register(this::tick);
		net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderEvents.END_MAIN.register(c -> drawn++);
	}

	void tick(Minecraft mc) {
		try {
			step(mc);
		} catch (Exception e) {
			LOG.error("film: stopped", e);
			finish(mc, "error: " + e);
		}
	}

	File dir(Minecraft mc) {
		File d = new File(mc.gameDirectory, "film");
		d.mkdirs();
		return d;
	}

	void status(Minecraft mc, String s) {
		try {
			Files.writeString(new File(dir(mc), "status.txt").toPath(), s, StandardCharsets.UTF_8);
		} catch (Exception ignored) {
		}
	}

	void step(Minecraft mc) throws Exception {
		mc.options.pauseOnLostFocus = false;
		// Without this the game draws only 10 pictures a second after ten minutes without a key press.
		if (mc.options.inactivityFpsLimit().get() != net.minecraft.client.InactivityFpsLimit.MINIMIZED)
			mc.options.inactivityFpsLimit().set(net.minecraft.client.InactivityFpsLimit.MINIMIZED);
		if (mc.level == null || mc.player == null) {
			menuTicks++;
			if (!opened && menuTicks > 100 && new File(mc.gameDirectory, "saves/film").isDirectory()) {
				opened = true;
				status(mc, "opening the world");
				mc.createWorldOpenFlows().openWorld("film", () -> {});
			}
			return;
		}
		if (!hudHidden) {
			Field f = mc.gui.hud.getClass().getDeclaredField("isHidden");
			f.setAccessible(true);
			f.setBoolean(mc.gui.hud, true);
			hudHidden = true;
			status(mc, "ready");
		}
		if (hasCam) pose(mc);
		ticks++;
		do {
		more = false;
		switch (phase) {
			case "idle" -> {
				if (ticks % 10 != 0) return;
				File[] waiting = new File(dir(mc), "jobs").listFiles((d, n) -> n.endsWith(".json"));
				if (waiting == null || waiting.length == 0) return;
				java.util.Arrays.sort(waiting, java.util.Comparator.comparingLong(File::lastModified));
				File j = waiting[0];
				jobFile = j;  // before reading it: a job that cannot be read is put away with its error, not tried for ever
				JsonObject job = JsonParser.parseString(Files.readString(j.toPath(), StandardCharsets.UTF_8)).getAsJsonObject();
				frames = job.getAsJsonArray("frames");
				outDir = new File(job.get("out").getAsString());
				outDir.mkdirs();
				if (job.has("size")) {
					JsonArray s = job.getAsJsonArray("size");
					mc.getWindow().setWindowed(s.get(0).getAsInt(), s.get(1).getAsInt());
				}
				index = 0;
				shotError = null;
				phase = "next";
			}
			case "next" -> {
				if (shotError != null) throw new RuntimeException(shotError);
				if (index >= frames.size()) {
					if (saving.get() > 0) return;
					finish(mc, "done " + frames.size());
					return;
				}
				JsonObject f = frames.get(index).getAsJsonObject();
				IntegratedServer server = mc.getSingleplayerServer();
				if (f.has("cam")) {
					JsonArray a = f.getAsJsonArray("cam");
					double nx = a.get(0).getAsDouble(), ny = a.get(1).getAsDouble(), nz = a.get(2).getAsDouble();
					double d2 = (nx - cx) * (nx - cx) + (ny - cy) * (ny - cy) + (nz - cz) * (nz - cz);
					boolean far = !hasCam || index == 0 && !jumped || d2 > 24 * 24;
					cx = nx;
					cy = ny;
					cz = nz;
					cyaw = a.get(3).getAsFloat();
					cpitch = a.get(4).getAsFloat();
					hasCam = true;
					pose(mc);
					if (far && server != null) {
						// A far jump: the game's server must put the camera there itself and load the ground
						// before anything is built or filmed; moved only on our side, it walks the whole way.
						jumped = true;
						order(server, "tp @a " + cx + " " + cy + " " + cz);
						wait = 60;
						waited = 0;
						phase = "jump";
						return;
					}
				}
				jumped = false;
				if (f.has("cmd") && server != null) {
					for (JsonElement c : f.getAsJsonArray("cmd")) order(server, c.getAsString());
				}
				if (f.has("fov")) mc.options.fov().set(f.get("fov").getAsInt());
				wait = f.has("settle") ? f.get("settle").getAsInt() : 3;
				waited = 0;
				phase = "wait";
			}
			case "jump" -> {
				if (answered()) wait--;
				if (wait <= 0) phase = "next";
			}
			case "wait" -> {
				if (!answered()) return;
				if (--wait > 0) return;
				JsonObject f = frames.get(index).getAsJsonObject();
				if (!f.has("file")) {
					index++;
					phase = "next";
					return;
				}
				// The picture is taken only after two whole new pictures were drawn: the one on screen
				// may still show the step before.
				drawnAt = drawn;
				phase = "draw";
			}
			case "draw" -> {
				if (drawn - drawnAt < 2 || saving.get() > 10) return;
				JsonObject f = frames.get(index).getAsJsonObject();
				File out = new File(outDir, f.get("file").getAsString());
				saving.incrementAndGet();
				Screenshot.takeScreenshot(mc.gameRenderer.mainRenderTarget(), img -> savers.submit(() -> {
					try {
						img.writeToFile(out);
					} catch (Exception e) {
						shotError = e.toString();
					} finally {
						img.close();
						saving.decrementAndGet();
					}
				}));
				index++;
				if (index % 10 == 0) status(mc, jobFile.getName() + ": frame " + index + " of " + frames.size());
				phase = "next";
				more = true;
			}
			default -> phase = "idle";
		}
		} while (more);
	}

	/** The job leaves the line: its file goes to film/done, with one line saying how it ended. */
	void finish(Minecraft mc, String word) {
		status(mc, word);
		try {
			if (jobFile != null && jobFile.isFile()) {
				File done = new File(dir(mc), "done");
				done.mkdirs();
				Files.move(jobFile.toPath(), new File(done, jobFile.getName()).toPath(), StandardCopyOption.REPLACE_EXISTING);
				Files.writeString(new File(done, jobFile.getName().replace(".json", ".txt")).toPath(), word, StandardCharsets.UTF_8);
			}
		} catch (Exception e) {
			LOG.error("film: could not put the job away", e);
		}
		jobFile = null;
		frames = null;
		phase = "idle";
	}

	/** Hand one command to the game's server; `open` counts those it has not carried out yet. */
	void order(IntegratedServer server, String text) {
		open.incrementAndGet();
		server.execute(() -> {
			try {
				server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), text);
			} finally {
				open.decrementAndGet();
			}
		});
	}

	/** True when the server has carried out every command so far. Gives up after two minutes. */
	boolean answered() {
		if (open.get() <= 0) return true;
		if (++waited > 2400) {
			open.set(0);
			throw new RuntimeException("the game's server did not carry out the commands within two minutes");
		}
		return false;
	}

	void pose(Minecraft mc) {
		mc.player.snapTo(cx, cy, cz, cyaw, cpitch);
		mc.player.setYHeadRot(cyaw);
		mc.player.setOldPosAndRot();
		mc.player.setDeltaMovement(0, 0, 0);
	}
}
