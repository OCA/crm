/** @odoo-module **/

import {Component, useChildSubEnv, useState} from "@odoo/owl";
import {Chatter} from "@mail/chatter/web_portal/chatter";
import {registry} from "@web/core/registry";
import {standardFieldProps} from "@web/views/fields/standard_field_props";

export class CrmRelatedChatterField extends Component {
    static template = "crm_sale_order_chatter.RelatedChatterField";
    static components = {Chatter};
    static props = {...standardFieldProps};

    setup() {
        this.state = useState({selectedThreadId: false});
        useChildSubEnv({chatter: {fetchData: true, fetchMessages: true}});
    }

    get threadModel() {
        return this.props.record.resModel === "sale.order" ? "crm.lead" : "sale.order";
    }

    get activeThread() {
        const threads = this.threads;
        return (
            threads.find((thread) => thread.id === this.state.selectedThreadId) ||
            threads[0]
        );
    }

    onThreadSelected(event) {
        this.state.selectedThreadId = Number(event.target.value);
    }

    get threads() {
        const value = this.props.record.data[this.props.name];
        if (Array.isArray(value)) {
            const [id, title] = value;
            return id ? [{id, title}] : [];
        }
        return (value?.records || [])
            .filter((record) => Number.isInteger(record.resId))
            .map((record) => ({
                id: record.resId,
                title:
                    record.data.name || record.data.display_name || `#${record.resId}`,
            }));
    }
}

registry.category("fields").add("crm_opportunity_chatter", {
    component: CrmRelatedChatterField,
});
registry.category("fields").add("crm_linked_order_chatter", {
    component: CrmRelatedChatterField,
});
