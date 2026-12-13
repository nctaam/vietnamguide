<?php
if (! defined('ABSPATH')) {
    exit;
}
$vg_search_id = wp_unique_id('vg-search-');
?>
<form role="search" method="get" class="search-form" action="<?php echo esc_url(home_url('/')); ?>">
    <label for="<?php echo esc_attr($vg_search_id); ?>">
        <span class="screen-reader-text"><?php esc_html_e('Search Vietnam guides', 'vietnamguide-premium'); ?></span>
        <input
            type="search"
            id="<?php echo esc_attr($vg_search_id); ?>"
            class="search-field"
            placeholder="<?php esc_attr_e('Search cities, routes, visa, costs...', 'vietnamguide-premium'); ?>"
            value="<?php echo esc_attr(get_search_query(false)); ?>"
            name="s"
            autocomplete="off"
        />
    </label>
    <button type="submit" class="search-submit"><?php esc_html_e('Search', 'vietnamguide-premium'); ?></button>
</form>
