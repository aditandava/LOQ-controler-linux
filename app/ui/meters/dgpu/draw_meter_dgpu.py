def draw_meter_dgpu(cr, width, height, view):
    cr.save()
    meter_space(cr, width, height, METER_BOX["dgpu"])
    if view.active:
        draw_gpu_die(cr, view, METER_DGPU, METER_DGPU_LIGHT, METER_DGPU_DEEP)
    else:
        draw_gpu_die(cr, view, METER_NO_READING, METER_NO_READING, METER_NO_READING)
    cr.restore()
