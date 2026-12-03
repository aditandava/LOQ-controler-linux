def draw_meter_igpu(cr, width, height, view):
    cr.save()
    meter_space(cr, width, height, METER_BOX["igpu"])
    if view.active:
        draw_gpu_die(cr, view, METER_IGPU, METER_IGPU_LIGHT, METER_IGPU_DEEP)
    else:
        draw_gpu_die(cr, view, METER_NO_READING, METER_NO_READING, METER_NO_READING)
    cr.restore()
