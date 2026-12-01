shader_type canvas_item;
// A strip of a painting carried on past its room's edge (scripts/components/room_art.gd): fully
// there at the edge, fading out over its width. The strip is mirrored, so its own x runs from its
// far end (0) to the room's edge (width).

uniform float width = 240.0;

varying float local_x;

void vertex() {
	local_x = VERTEX.x;
}

void fragment() {
	// COLOR already holds the texture times the sprite's colour.
	COLOR.a *= smoothstep(0.0, 1.0, clamp(local_x / width, 0.0, 1.0));
}
