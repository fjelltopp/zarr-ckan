import pytest
from ckan.lib.helpers import url_for


def get_template(app, template_name):
    template = app.flask_app.jinja_env.get_template(template_name)
    variables = {}
    app.flask_app.update_template_context(variables)
    return template, variables


def render_block(app, template_name, block_name):
    """
    Renders a single block of one of our templates, so the block can be tested
    without the rest of the page (which needs ckanext-fjelltopp-theme).
    """
    template, variables = get_template(app, template_name)
    context = template.new_context(variables)
    return ''.join(template.blocks[block_name](context))


@pytest.mark.usefixtures('with_plugins')
class TestFaqPage():

    def test_faq_route_is_registered(self, app):
        with app.flask_app.test_request_context():
            assert url_for('zarr.faq') == '/faq'

    def test_faq_template_extends_page_layout(self, app):
        with app.flask_app.test_request_context():
            template, variables = get_template(app, 'home/faq.html')
            # Only the start of the page is rendered, enough to resolve the parent template
            page_start = next(template.generate(variables))
        assert '<!DOCTYPE html>' in page_start

    def test_faq_template_content(self, app):
        with app.flask_app.test_request_context():
            content = render_block(app, 'home/faq.html', 'primary_content')
        assert 'Frequently Asked Questions' in content

    @pytest.mark.parametrize('block', ['nav_items_signed', 'nav_items_unsigned'])
    def test_faq_link_in_navigation(self, app, block):
        with app.flask_app.test_request_context():
            navigation = render_block(app, 'header.html', block)
        for href in ['/organization/', '/dataset/', '/about', '/faq']:
            assert f'href="{href}"' in navigation
