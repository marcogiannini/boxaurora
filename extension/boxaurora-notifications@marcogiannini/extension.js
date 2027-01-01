// Cinnamon scales every notification image to 125 px, even tiny ones, and may ignore proportions.
// This extension keeps small images at their real size and large ones in proportion.
const Gio = imports.gi.Gio;
const GdkPixbuf = imports.gi.GdkPixbuf;
const St = imports.gi.St;
const { NotificationDaemon } = imports.ui.notificationDaemon;

const MAX = 125;        // same limit as Cinnamon
const HEADER = 32;      // title row above the image, in px
const NAMED_ICON = 48;  // images given as an icon name
let original = null;

// Real [width, height] of the image sent with a notification, or null if unknown
function realSize(hints) {
    if (hints['image-data']) return [hints['image-data'][0], hints['image-data'][1]];
    let path = hints['image-path'];
    if (!path) return null;
    if (path.startsWith('file://')) path = Gio.File.new_for_uri(path).get_path();
    if (!path || !path.startsWith('/')) return null;
    let [format, width, height] = GdkPixbuf.Pixbuf.get_file_info(path);
    return format && width > 0 && height > 0 ? [width, height] : null;
}

function fixImage(ndata) {
    let bin = ndata.notification && ndata.notification._imageBin;
    let image = bin && bin.get_child();
    if (ndata.notification) ndata.notification._table.set_style(null);
    if (!image) return;
    if (image instanceof St.Icon) {
        image.set_icon_size(NAMED_ICON);
        ndata.notification._table.set_style(`min-height: ${NAMED_ICON + HEADER}px;`);
        return;
    }
    let size = realSize(ndata.hints);
    if (!size) return;
    let ratio = Math.min(1, MAX / Math.max(size[0], size[1]));
    let [width, height] = [Math.round(size[0] * ratio), Math.round(size[1] * ratio)];
    image.set_size(width * global.ui_scale, height * global.ui_scale);
    ndata.notification._table.set_style(`min-height: ${height + HEADER}px;`);
}

function init() {}

function enable() {
    original = NotificationDaemon.prototype._notifyForSource;
    let wrapped = original;
    NotificationDaemon.prototype._notifyForSource = function(source, ndata) {
        let result = wrapped.call(this, source, ndata);
        try { fixImage(ndata); } catch (e) { global.logError(e); }   // never block a notification
        return result;
    };
}

function disable() {
    if (original) NotificationDaemon.prototype._notifyForSource = original;
    original = null;
}
