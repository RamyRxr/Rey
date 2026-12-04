// Where a room's background shows, across the world (x, in world pixels): it fades in over a band
// at the room's left edge (where it meets the room to its left) and, for its far layers in front
// of the sky, out over a band at its right edge. Rooms side by side so blend their backgrounds at
// the line where they meet, instead of all at once (RoomArt.set_background_bands). The defaults
// show it everywhere.
uniform float fade_in_from = -2.0e9;
uniform float fade_in_to = -1.0e9;
uniform float fade_out_from = 1.0e9;
uniform float fade_out_to = 2.0e9;

float room_band(float world_x) {
	return smoothstep(fade_in_from, fade_in_to, world_x) * (1.0 - smoothstep(fade_out_from, fade_out_to, world_x));
}
