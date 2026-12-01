<?php
/**
 * Plugin Name: horiqo · Propuestas automáticas
 * Description: Verificación por código de email, control de duplicados y límites para el cuestionario «Tu web desde 249 €». Envía las solicitudes verificadas a Zapier.
 * Version: 1.3.3
 * Author: horiqo
 */

if (!defined('ABSPATH')) exit;

define('HQP_TABLA', 'hqp_solicitudes');
define('HQP_CADUCA', 10 * MINUTE_IN_SECONDS);   // el código vale 10 minutos
define('HQP_MAX_CODIGOS_DEF', 5);                // códigos por email y hora (se puede cambiar en Ajustes)
define('HQP_MAX_FALLOS', 5);                     // intentos fallidos por código
define('HQP_MAX_IP_HORA_DEF', 20);               // peticiones de código por conexión y hora (se puede cambiar en Ajustes)
define('HQP_MAX_DIA', 20);                       // propuestas al día; el resto queda en cola
define('HQP_TOPE_DIA', 60);                      // tope duro: a partir de aquí no se aceptan más ese día
define('HQP_MAX_CODIGOS_HORA', 40);              // códigos enviados en total por hora (que nadie use el servidor para mandar correos)

/* ── Tabla de solicitudes ───────────────────────────────── */
register_activation_hook(__FILE__, function () {
    global $wpdb;
    $t = $wpdb->prefix . HQP_TABLA;
    $c = $wpdb->get_charset_collate();
    require_once ABSPATH . 'wp-admin/includes/upgrade.php';
    dbDelta("CREATE TABLE $t (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        creado DATETIME NOT NULL,
        email VARCHAR(190) NOT NULL,
        telefono VARCHAR(20) NOT NULL,
        dominio VARCHAR(190) NOT NULL DEFAULT '',
        negocio VARCHAR(190) NOT NULL,
        nombre VARCHAR(190) NOT NULL,
        estado VARCHAR(20) NOT NULL DEFAULT 'verificado',
        datos LONGTEXT NULL,
        PRIMARY KEY (id),
        KEY email (email),
        KEY telefono (telefono),
        KEY dominio (dominio)
    ) $c;");
});

/* ── Ajustes: URL del webhook de Zapier y claves de Turnstile ─ */
add_action('admin_menu', function () {
    add_options_page('Propuestas horiqo', 'Propuestas horiqo', 'manage_options', 'hqp', 'hqp_ajustes');
});
add_action('admin_init', function () {
    foreach (['hqp_webhook', 'hqp_turnstile_secret', 'hqp_origen'] as $o) register_setting('hqp', $o, ['sanitize_callback' => 'sanitize_text_field']);
    foreach (['hqp_lim_ip', 'hqp_lim_email'] as $o) register_setting('hqp', $o, ['sanitize_callback' => 'absint']);
    // La clave de Resend nunca se vuelve a mostrar: vacío = se queda la que hay. Solo se aceptan claves «re_…»
    // (así el autocompletado del navegador no puede colar la contraseña de WordPress).
    register_setting('hqp', 'hqp_resend_key', ['sanitize_callback' => function ($v) {
        $v = trim(sanitize_text_field((string) $v));
        $antes = get_option('hqp_resend_key');
        if ($v === '') return $antes;
        if (!preg_match('/^re_[A-Za-z0-9_]{10,}$/', $v)) { add_settings_error('hqp_resend_key', 'hqp_resend_key', 'La clave de Resend no es válida (empieza por re_). Se mantiene la anterior.'); return $antes; }
        return $v;
    }]);
});
function hqp_ajustes() {
    global $wpdb;
    $t = $wpdb->prefix . HQP_TABLA;
    $n = (int) $wpdb->get_var("SELECT COUNT(*) FROM $t"); ?>
    <div class="wrap"><h1>Propuestas horiqo</h1>
    <form method="post" action="options.php"><?php settings_fields('hqp'); ?>
      <table class="form-table">
        <tr><th>Webhook de Zapier</th><td><input class="regular-text" name="hqp_webhook" value="<?php echo esc_attr(get_option('hqp_webhook')); ?>"></td></tr>
        <tr><th>Clave secreta de Turnstile</th><td><input class="regular-text" name="hqp_turnstile_secret" value="<?php echo esc_attr(get_option('hqp_turnstile_secret')); ?>"><p class="description">Opcional. Si se rellena, se exige el «no soy un robot» invisible.</p></td></tr>
        <tr><th>Clave de Resend</th><td><?php $rk = (string) get_option('hqp_resend_key'); ?><input class="regular-text" type="text" autocomplete="off" spellcheck="false" name="hqp_resend_key" value="" placeholder="<?php echo $rk ? esc_attr('Guardada: re_…' . substr($rk, -4) . ' (déjalo vacío para mantenerla)') : 'Pega aquí la clave re_…'; ?>"><p class="description"><?php echo $rk ? '✅ Los correos salen por Resend desde info@horiqo.com.' : '⚠️ Sin clave: los correos salen por el correo de WordPress.'; ?></p></td></tr>
        <tr><th>Antispam</th><td>
          <label>Códigos por email y hora <input type="number" min="1" max="1000" class="small-text" name="hqp_lim_email" value="<?php echo (int) hqp_limite('hqp_lim_email', HQP_MAX_CODIGOS_DEF); ?>"></label>&nbsp;&nbsp;
          <label>Peticiones por conexión y hora <input type="number" min="1" max="1000" class="small-text" name="hqp_lim_ip" value="<?php echo (int) hqp_limite('hqp_lim_ip', HQP_MAX_IP_HORA_DEF); ?>"></label>
          <p class="description">Si una oficina con muchos clientes comparte conexión, sube el segundo número.</p></td></tr>
        <tr><th>Dominio permitido</th><td><input class="regular-text" name="hqp_origen" value="<?php echo esc_attr(get_option('hqp_origen', home_url())); ?>"></td></tr>
      </table><?php submit_button(); ?></form>
    <h2>Antispam</h2>
    <form method="post" action="<?php echo esc_url(admin_url('admin-post.php')); ?>"><input type="hidden" name="action" value="hqp_reiniciar"><?php wp_nonce_field('hqp_reiniciar'); ?>
      <?php submit_button('Reiniciar contadores', 'secondary', 'submit', false); ?> <span class="description">Desbloquea al momento a quien haya llegado al límite (por ejemplo, tras hacer pruebas).</span></form>
    <h2>Probar Resend</h2>
    <?php $u = get_option('hqp_resend_ultimo'); if ($u) { ?><p>Último envío por Resend: <b><?php echo esc_html($u['fecha']); ?></b> · respuesta <b><?php echo (int) $u['codigo']; ?></b> · <?php echo esc_html($u['detalle']); ?></p><?php } ?>
    <form method="post" action="<?php echo esc_url(admin_url('admin-post.php')); ?>"><input type="hidden" name="action" value="hqp_probar"><?php wp_nonce_field('hqp_probar'); ?>
      <?php submit_button('Enviarme un código de prueba', 'secondary', 'submit', false); ?> <span class="description">Llega a <?php echo esc_html(wp_get_current_user()->user_email); ?></span></form>
    <p>Solicitudes guardadas: <b><?php echo $n; ?></b></p>
    <h2>Borrar los datos de una persona</h2><p>Si alguien pide que borremos sus datos, escribe su email. Se borra su solicitud (los archivos subidos hay que quitarlos a mano de Medios).</p>
    <form method="post" action="<?php echo esc_url(admin_url('admin-post.php')); ?>"><input type="hidden" name="action" value="hqp_borrar"><?php wp_nonce_field('hqp_borrar'); ?>
      <input type="email" name="email" class="regular-text" required> <?php submit_button('Borrar', 'delete', 'submit', false); ?></form></div>
<?php }

add_action('admin_post_hqp_borrar', function () {
    if (!current_user_can('manage_options')) wp_die('No permitido');
    check_admin_referer('hqp_borrar');
    global $wpdb;
    $email = hqp_email($_POST['email'] ?? '');
    $n = $email ? (int) $wpdb->delete($wpdb->prefix . HQP_TABLA, ['email' => $email]) : 0;
    wp_safe_redirect(add_query_arg('borradas', $n, admin_url('options-general.php?page=hqp'))); exit;
});

/* ── Envío de correos: Resend si hay clave, si no wp_mail ── */
function hqp_plantilla($nombre, $vars) {
    $dir = plugin_dir_path(__FILE__) . 'emails/';
    $html = (string) @file_get_contents($dir . $nombre . '.html');
    $txt = (string) @file_get_contents($dir . $nombre . '.txt');
    foreach ($vars as $k => $v) {
        $html = str_replace('{{{' . $k . '}}}', esc_html($v), $html);
        $txt = str_replace('{{{' . $k . '}}}', $v, $txt);
    }
    return [$html, $txt];
}
function hqp_enviar_email($para, $asunto, $plantilla, $vars, $idem = '') {
    [$html, $txt] = hqp_plantilla($plantilla, $vars);
    $clave = get_option('hqp_resend_key');
    if ($clave && $html) {
        $cab = ['Authorization' => 'Bearer ' . $clave, 'Content-Type' => 'application/json'];
        if ($idem) $cab['Idempotency-Key'] = substr($idem, 0, 256);
        $r = wp_remote_post('https://api.resend.com/emails', ['timeout' => 10, 'headers' => $cab, 'body' => wp_json_encode([
            'from' => 'horiqo <info@horiqo.com>', 'reply_to' => 'info@horiqo.com', 'to' => [$para],
            'subject' => $asunto, 'html' => $html, 'text' => $txt, 'tags' => [['name' => 'tipo', 'value' => $plantilla]],
        ])]);
        $code = is_wp_error($r) ? 0 : (int) wp_remote_retrieve_response_code($r);
        $detalle = is_wp_error($r) ? $r->get_error_message() : substr(wp_strip_all_tags((string) wp_remote_retrieve_body($r)), 0, 300);
        update_option('hqp_resend_ultimo', ['fecha' => current_time('mysql'), 'codigo' => $code, 'detalle' => $code >= 200 && $code < 300 ? 'OK' : $detalle], false);
        if ($code >= 200 && $code < 300) return true;
        error_log('horiqo-propuestas: Resend respondió ' . $code . ' al enviar ' . $plantilla); // sin datos personales
    }
    return wp_mail($para, $asunto, $txt, ['From: horiqo <info@horiqo.com>']);
}

/* ── Utilidades ─────────────────────────────────────────── */
// Solo REMOTE_ADDR: las cabeceras tipo CF-Connecting-IP o X-Forwarded-For las puede inventar cualquiera y saltarse los límites.
function hqp_ip() { return sanitize_text_field($_SERVER['REMOTE_ADDR'] ?? ''); }
// Texto que va en un email: sin enlaces ni saltos de línea, corto. Evita que alguien use nuestro correo para mandar spam a terceros.
function hqp_texto_email($t) {
    $t = preg_replace('#(https?://|www\.)\S*#i', '', (string) $t);
    $t = preg_replace('/[^\p{L}\p{N} .\'-]/u', '', $t);
    return mb_substr(trim($t), 0, 40);
}
function hqp_nombre_archivo($pre, $neg, $k, $ext) { return $pre . '-' . sanitize_title(mb_substr((string) $neg, 0, 40)) . '-' . wp_generate_password(10, false) . "-$k.$ext"; }
function hqp_email($e) { $e = strtolower(trim((string) $e)); return is_email($e) ? $e : ''; }
function hqp_tel($t) {
    $t = preg_replace('/[\s.\-()]/', '', (string) $t);
    $t = preg_replace('/^(\+34|0034)/', '', $t);
    return preg_match('/^[6789]\d{8}$/', $t) ? '+34' . $t : '';
}
function hqp_dominio($u) {
    if (!$u) return '';
    if (!preg_match('#^https?://#i', $u)) $u = 'https://' . $u;
    $h = strtolower((string) wp_parse_url($u, PHP_URL_HOST));
    return preg_replace('/^www\./', '', $h);
}
function hqp_desechable($email) {
    $lista = ['mailinator.com','10minutemail.com','guerrillamail.com','yopmail.com','tempmail.com','temp-mail.org','trashmail.com','getnada.com','sharklasers.com','dispostable.com','maildrop.cc','fakeinbox.com','throwawaymail.com','mohmal.com','emailondeck.com'];
    $d = substr(strrchr($email, '@'), 1);
    foreach ($lista as $x) if ($d === $x || str_ends_with($d, '.' . $x)) return true;
    return false;
}
function hqp_contar($clave, $ventana) {
    $clave .= '_' . gmdate('YmdH'); // ventana fija: la hora en curso
    $n = (int) get_transient($clave) + 1;
    set_transient($clave, $n, $ventana);
    $idx = (array) get_option('hqp_contadores', []);
    if (!in_array($clave, $idx, true)) { $idx[] = $clave; update_option('hqp_contadores', array_slice($idx, -500), false); }
    return $n;
}
function hqp_limite($opcion, $def) { $v = (int) get_option($opcion, $def); return $v > 0 ? min($v, 1000) : $def; }
function hqp_existe($email, $tel, $dom = '') {
    global $wpdb;
    $t = $wpdb->prefix . HQP_TABLA;
    $sql = $wpdb->prepare("SELECT id FROM $t WHERE email = %s OR telefono = %s", $email, $tel);
    if ($dom) $sql = $wpdb->prepare("SELECT id FROM $t WHERE email = %s OR telefono = %s OR dominio = %s", $email, $tel, $dom);
    return (int) $wpdb->get_var($sql);
}
function hqp_turnstile_ok($token) {
    $secret = get_option('hqp_turnstile_secret');
    if (!$secret) return true;
    $r = wp_remote_post('https://challenges.cloudflare.com/turnstile/v0/siteverify', ['body' => ['secret' => $secret, 'response' => (string) $token, 'remoteip' => hqp_ip()], 'timeout' => 10]);
    if (is_wp_error($r)) return false;
    $j = json_decode(wp_remote_retrieve_body($r), true);
    return !empty($j['success']);
}
function hqp_res($ok, $extra = []) { $r = new WP_REST_Response(array_merge(['ok' => $ok], $extra), 200); $r->header('Cache-Control', 'no-store'); return $r; }

/* ── Endpoints: /wp-json/horiqo/v1/{codigo,verificar,enviar} ─ */
add_action('rest_api_init', function () {
    $base = ['permission_callback' => '__return_true', 'methods' => 'POST'];

    // 1) Pedir código
    register_rest_route('horiqo/v1', '/codigo', $base + ['callback' => function (WP_REST_Request $r) {
        $email = hqp_email($r['email']);
        $tel = hqp_tel($r['telefono']);
        $nombre = sanitize_text_field($r['nombre']);
        $negocio = sanitize_text_field($r['negocio']);
        if (!$email || !$tel || mb_strlen($nombre) < 3 || mb_strlen($negocio) < 2) return hqp_res(false, ['motivo' => 'datos']);
        if (hqp_desechable($email)) return hqp_res(false, ['motivo' => 'datos']);
        if (!hqp_turnstile_ok($r['turnstile'])) return hqp_res(false, ['motivo' => 'robot']);
        if (hqp_contar('hqp_ip_' . md5(hqp_ip()), HOUR_IN_SECONDS) > hqp_limite('hqp_lim_ip', HQP_MAX_IP_HORA_DEF)) return hqp_res(false, ['motivo' => 'limite']);
        if (hqp_contar('hqp_em_' . md5($email), HOUR_IN_SECONDS) > hqp_limite('hqp_lim_email', HQP_MAX_CODIGOS_DEF)) return hqp_res(false, ['motivo' => 'limite']);
        if (hqp_contar('hqp_global_' . gmdate('YmdH'), HOUR_IN_SECONDS) > HQP_MAX_CODIGOS_HORA) return hqp_res(false, ['motivo' => 'limite']);
        if (hqp_existe($email, $tel)) {
            // Misma respuesta que si fuera nuevo: así nadie puede averiguar quién nos ha pedido propuesta.
            hqp_aviso_duplicado($email, $nombre);
            return hqp_res(true);
        }
        $codigo = (string) random_int(100000, 999999);
        set_transient('hqp_cod_' . md5($email), ['hash' => wp_hash_password($codigo), 'fallos' => 0, 'tel' => $tel], HQP_CADUCA);
        $enviado = hqp_enviar_email($email, "Tu código de horiqo: $codigo", 'codigo', ['NOMBRE' => hqp_texto_email($nombre), 'CODIGO' => $codigo], 'codigo/' . md5($email . $codigo));
        return hqp_res((bool) $enviado, $enviado ? [] : ['motivo' => 'email']);
    }]);

    // 2) Verificar código → devuelve un token de un solo uso
    register_rest_route('horiqo/v1', '/verificar', $base + ['callback' => function (WP_REST_Request $r) {
        $email = hqp_email($r['email']);
        $codigo = preg_replace('/\D/', '', (string) $r['codigo']);
        $k = 'hqp_cod_' . md5($email);
        $d = get_transient($k);
        if (!$email || !$d) return hqp_res(false, ['motivo' => 'caducado']);
        if ($d['fallos'] >= HQP_MAX_FALLOS) { delete_transient($k); return hqp_res(false, ['motivo' => 'limite']); }
        if (!wp_check_password($codigo, $d['hash'])) {
            $d['fallos']++;
            set_transient($k, $d, HQP_CADUCA);
            return hqp_res(false, ['motivo' => 'codigo']);
        }
        delete_transient($k);
        $token = wp_generate_password(32, false);
        set_transient('hqp_tok_' . $token, ['email' => $email, 'tel' => $d['tel']], HOUR_IN_SECONDS);
        return hqp_res(true, ['token' => $token]);
    }]);

    // 3) Enviar el cuestionario completo (solo con token válido)
    register_rest_route('horiqo/v1', '/enviar', $base + ['callback' => function (WP_REST_Request $r) {
        global $wpdb;
        $token = preg_replace('/[^A-Za-z0-9]/', '', (string) $r['token']);
        $tok = $token ? get_transient('hqp_tok_' . $token) : false;
        if (!$tok) return hqp_res(false, ['motivo' => 'token']);
        delete_transient('hqp_tok_' . $token);
        $datos = $r->get_json_params();
        if (!is_array($datos)) return hqp_res(false, ['motivo' => 'datos']);
        $hoy = (int) $wpdb->get_var($wpdb->prepare("SELECT COUNT(*) FROM {$wpdb->prefix}" . HQP_TABLA . " WHERE creado >= %s", current_time('Y-m-d 00:00:00')));
        if ($hoy >= HQP_TOPE_DIA) return hqp_res(false, ['motivo' => 'limite']);
        $dom = hqp_dominio(esc_url_raw($datos['url'] ?? ''));
        if (hqp_existe($tok['email'], $tok['tel'], $dom)) return hqp_res(false, ['motivo' => 'duplicado']);

        // El logo llega en base64: se guarda en la biblioteca de medios y se pasa la URL
        $logo_url = '';
        if (!empty($datos['logo']) && preg_match('#^data:image/(png|jpe?g|webp|svg\+xml);base64,#', $datos['logo'], $m)) {
            $bin = base64_decode(substr($datos['logo'], strpos($datos['logo'], ',') + 1));
            if ($bin && strlen($bin) <= 5 * MB_IN_BYTES && $m[1] !== 'svg+xml' && @getimagesizefromstring($bin)) {
                $ext = $m[1] === 'jpeg' ? 'jpg' : $m[1];
                $up = wp_upload_bits(hqp_nombre_archivo('logo', $datos['negocio'] ?? 'cliente', 0, $ext), null, $bin);
                if (empty($up['error'])) $logo_url = $up['url'];
            }
        }
        // La carta (PDF o fotos) también se guarda en medios
        $carta_urls = [];
        foreach (array_slice((array) ($datos['cartaArchivos'] ?? []), 0, 6) as $k => $f) {
            $tipos = ['application/pdf' => 'pdf', 'image/png' => 'png', 'image/jpeg' => 'jpg', 'image/jpg' => 'jpg', 'image/webp' => 'webp', 'text/csv' => 'csv',
                      'application/vnd.ms-excel' => 'xls', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' => 'xlsx'];
            if (empty($f['datos']) || !preg_match('#^data:([a-z0-9.+/-]+);base64,#i', $f['datos'], $m) || !isset($tipos[strtolower($m[1])])) continue;
            $bin = base64_decode(substr($f['datos'], strpos($f['datos'], ',') + 1));
            if (!$bin || strlen($bin) > 10 * MB_IN_BYTES) continue;
            $ext = $tipos[strtolower($m[1])];
            $up = wp_upload_bits(hqp_nombre_archivo('archivo', $datos['negocio'] ?? 'cliente', $k, $ext), null, $bin);
            if (empty($up['error'])) $carta_urls[] = $up['url'];
        }
        // Fotos del negocio (ya comprimidas en el navegador): solo imágenes reales, máx. 12 de 4 MB. La portada va primero.
        $fotos_urls = [];
        $fotos = array_slice((array) ($datos['fotos'] ?? []), 0, 12);
        $pi = (int) ($datos['fotoPortada'] ?? 0);
        if (isset($fotos[$pi])) { $f = $fotos[$pi]; unset($fotos[$pi]); array_unshift($fotos, $f); }
        foreach ($fotos as $k => $f) {
            if (empty($f['datos']) || !preg_match('#^data:image/(jpeg|png|webp);base64,#', $f['datos'], $m)) continue;
            $bin = base64_decode(substr($f['datos'], strpos($f['datos'], ',') + 1));
            if (!$bin || strlen($bin) > 4 * MB_IN_BYTES || !@getimagesizefromstring($bin)) continue;
            $ext = $m[1] === 'jpeg' ? 'jpg' : $m[1];
            $up = wp_upload_bits(hqp_nombre_archivo('foto', $datos['negocio'] ?? 'cliente', $k, $ext), null, $bin);
            if (empty($up['error'])) $fotos_urls[] = $up['url'];
        }
        foreach (['colorPrincipal', 'colorAcento', 'colorPropio'] as $c) if (isset($datos[$c]) && !preg_match('/^#[0-9a-fA-F]{6}$/', (string) $datos[$c])) $datos[$c] = '';
        unset($datos['logo'], $datos['cartaArchivos'], $datos['fotos'], $datos['token'], $datos['codigo']);
        $datos['fotos_urls'] = $fotos_urls;

        $estado = $hoy >= HQP_MAX_DIA ? 'cola' : 'verificado';
        $wpdb->insert($wpdb->prefix . HQP_TABLA, [
            'creado' => current_time('mysql'), 'email' => $tok['email'], 'telefono' => $tok['tel'], 'dominio' => $dom,
            'negocio' => sanitize_text_field($datos['negocio'] ?? ''), 'nombre' => sanitize_text_field($datos['nombre'] ?? ''),
            'estado' => $estado, 'datos' => wp_json_encode($datos),
        ]);
        $id = (int) $wpdb->insert_id;

        $hook = get_option('hqp_webhook');
        if ($hook) {
            wp_remote_post($hook, ['timeout' => 8, 'headers' => ['Content-Type' => 'application/json'], 'body' => wp_json_encode(array_merge($datos, [
                'id' => $id, 'email' => $tok['email'], 'telefono' => $tok['tel'], 'dominio' => $dom, 'logo_url' => $logo_url, 'archivos_urls' => implode(' ', $carta_urls), 'fotos_urls' => implode(' ', $fotos_urls), 'portada_url' => $fotos_urls[0] ?? '', 'estado' => $estado,
            ]))]);
        }
        return hqp_res(true, ['estado' => $estado]);
    }]);
});

function hqp_aviso_duplicado($email, $nombre) {
    if (get_transient('hqp_dup_' . md5($email))) return; // como mucho un aviso al día
    set_transient('hqp_dup_' . md5($email), 1, DAY_IN_SECONDS);
    hqp_enviar_email($email, 'Ya tienes tu propuesta de horiqo', 'duplicado', ['NOMBRE' => hqp_texto_email($nombre)], 'duplicado/' . md5($email) . '/' . gmdate('Ymd'));
}

/* ── Bloquear llamadas desde otros dominios ─────────────── */
add_filter('rest_pre_dispatch', function ($res, $server, $req) {
    if (strpos($req->get_route(), '/horiqo/v1/') !== 0) return $res;
    $origen = get_option('hqp_origen', home_url());
    $o = $_SERVER['HTTP_ORIGIN'] ?? '';
    if ($o && rtrim($o, '/') !== rtrim($origen, '/')) return new WP_REST_Response(['ok' => false, 'motivo' => 'origen'], 403);
    return $res;
}, 10, 3);

/* ── Shortcode [horiqo_cuestionario sector="hosteleria"] ──
   Muestra el cuestionario (cuestionario.html del plugin) en cualquier página, con altura automática. */
add_shortcode('horiqo_cuestionario', function ($atts) {
    $a = shortcode_atts(['sector' => ''], $atts, 'horiqo_cuestionario');
    $sector = sanitize_key($a['sector']);
    $src = plugins_url('cuestionario.html', __FILE__);
    $ver = filemtime(__DIR__ . '/cuestionario.html');
    $src = add_query_arg(array_filter(['sector' => $sector, 'v' => $ver]), $src);
    $id = 'hqp-' . wp_rand(1000, 999999);
    return '<iframe id="' . esc_attr($id) . '" src="' . esc_url($src) . '" title="Pide tu propuesta de web" loading="lazy" style="width:100%;min-height:760px;border:0;display:block" scrolling="no"></iframe>'
        . '<script>(function(){var f=document.getElementById(' . wp_json_encode($id) . ');addEventListener("message",function(e){'
        . 'if(e.origin!==location.origin||e.source!==f.contentWindow||!e.data||typeof e.data.hqpAltura!=="number")return;'
        . 'f.style.height=Math.max(500,Math.min(6000,e.data.hqpAltura))+"px";});})();</script>';
});

add_action('admin_post_hqp_probar', function () {
    if (!current_user_can('manage_options')) wp_die('No permitido');
    check_admin_referer('hqp_probar');
    hqp_enviar_email(wp_get_current_user()->user_email, 'Prueba de horiqo: 123456', 'codigo', ['NOMBRE' => 'prueba', 'CODIGO' => '123456'], 'prueba/' . time());
    wp_safe_redirect(admin_url('options-general.php?page=hqp')); exit;
});

add_action('admin_post_hqp_reiniciar', function () {
    if (!current_user_can('manage_options')) wp_die('No permitido');
    check_admin_referer('hqp_reiniciar');
    foreach ((array) get_option('hqp_contadores', []) as $k) delete_transient($k);
    update_option('hqp_contadores', [], false);
    wp_safe_redirect(admin_url('options-general.php?page=hqp')); exit;
});
