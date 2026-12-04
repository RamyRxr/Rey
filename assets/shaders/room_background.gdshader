shader_type canvas_item;
// A room's still background picture (its sky, mist), shown only within its band (room_band.gdshaderinc).
#include "res://assets/shaders/room_band.gdshaderinc"

varying float world_x;

void vertex() {
	world_x = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).x;
}

void fragment() {
	COLOR.a *= room_band(world_x);
}
