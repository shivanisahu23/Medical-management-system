frappe.pages['medicare-pharmacy-pa'].on_page_load = function (wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        // title: 'MediCare Pharmacy',
        single_column: true
    });

    $('#navbar-search').hide();
        $('#icon-search').hide();
        $('#es-line-notifications').hide();
        $('#es-line-down').hide();
        $('.navbar-nav').hide();



    $(frappe.render_template("medicare_pharmacy_pa", {})).appendTo(page.body);

    let cart = [];
    let searchTerm = '';

    let medicineItems = [];
    let otherItems = [];
    let medicinePage = 1;
    let otherPage = 1;
    const itemsPerPage = 6;

    function paginateItems(items, page) {
        const start = (page - 1) * itemsPerPage;
        return items.slice(start, start + itemsPerPage);
    }

    function createItemCard(item) {
        return `
            <div class="item-card">
                <div class="item-info">
                    <div class="item-name">${item.item_name}</div>
                    <div class="item-code">Code: ${item.name}</div>
                    <div class="item-rate">Rate in Rupees: ₹${item.standard_rate}</div>
                </div>
                <div style="display: flex; align-items: center; gap: 10px;">
                    <input type="number" min="1" value="1" class="item-qty-input" id="qty-${item.name}">
                    <input type="checkbox" class="item-checkbox" id="item-${item.name}" data-item='${JSON.stringify(item)}'>
                </div>
            </div>
        `;
    }

    function renderPaginatedItems() {
        const filteredMedicines = medicineItems.filter(item =>
            item.item_name.toLowerCase().includes(searchTerm.toLowerCase())
        );
        const filteredOthers = otherItems.filter(item =>
            item.item_name.toLowerCase().includes(searchTerm.toLowerCase())
        );

        const paginatedMedicines = paginateItems(filteredMedicines, medicinePage);
        const paginatedOthers = paginateItems(filteredOthers, otherPage);

        $('#medicine-items').html(
            paginatedMedicines.length
                ? paginatedMedicines.map(createItemCard).join('')
                : '<p>No matching medicines found.</p>'
        );

        $('#other-items').html(
            paginatedOthers.length
                ? paginatedOthers.map(createItemCard).join('')
                : '<p>No matching other items found.</p>'
        );

        $('#medicine-page').text(medicinePage);
        $('#other-page').text(otherPage);

        bindCheckboxListeners();
    }
    $('#item-search').on('input', function () {
        searchTerm = $(this).val().trim();
        medicinePage = 1;
        otherPage = 1;
        renderPaginatedItems();
    });



    function bindCheckboxListeners() {
        $('.item-checkbox').change(function () {
            const item = JSON.parse($(this).attr('data-item'));
            const qty = parseInt($(`#qty-${item.name}`).val()) || 1;

            if ($(this).is(':checked')) {
                item.qty = qty;
                if (!cart.find(i => i.name === item.name)) {
                    cart.push(item);
                }
            } else {
                cart = cart.filter(i => i.name !== item.name);
            }
            renderCart();
        });

        $('.item-qty-input').on('input', function () {
            const itemCode = this.id.replace('qty-', '');
            const newQty = parseInt($(this).val()) || 1;

            const cartItem = cart.find(i => i.name === itemCode);
            if (cartItem) {
                cartItem.qty = newQty;
                renderCart();
            }
        });
    }

    function renderCart() {
        const cartContainer = $('#cart-container');
        const totalPriceContainer = $('#total-price');
        cartContainer.empty();

        if (cart.length === 0) {
            cartContainer.html('<p class="empty-cart">No items in cart.</p>');
            totalPriceContainer.text('Total: ₹0');
            return;
        }

        let total = 0;
        cart.forEach(item => {
            const itemTotal = (item.standard_rate || 0) * (item.qty || 1);
            total += itemTotal;
            cartContainer.append(`
                <div class="cart-item">
                    ${item.item_name} (Code: ${item.name}) — Qty: ${item.qty} 
                    <br><small>₹${item.standard_rate} x ${item.qty} = ₹${itemTotal}</small>
                </div>
            `);
        });

        totalPriceContainer.text(`Total: ₹${total}`);
    }

    frappe.call({
        method: "medical_management.medical_management.page.medicare_pharmacy_pa.medicare_pharmacy_pa.get_all_items",
        callback: function (r) {
            if (r.message) {
                r.message.forEach(item => {
                    if (item.custom_is_medicine) {
                        medicineItems.push(item);
                    } else {
                        otherItems.push(item);
                    }
                });
                renderPaginatedItems();
            }
        }
    });

    $('#medicine-prev-btn').click(() => {
        if (medicinePage > 1) {
            medicinePage--;
            renderPaginatedItems();
        }
    });
    $('#medicine-next-btn').click(() => {
        if (medicinePage < Math.ceil(medicineItems.length / itemsPerPage)) {
            medicinePage++;
            renderPaginatedItems();
        }
    });

    $('#other-prev-btn').click(() => {
        if (otherPage > 1) {
            otherPage--;
            renderPaginatedItems();
        }
    });
    $('#other-next-btn').click(() => {
        if (otherPage < Math.ceil(otherItems.length / itemsPerPage)) {
            otherPage++;
            renderPaginatedItems();
        }
    });

    $(document).on('click', '#place-order-btn', function () {
        if (cart.length === 0) {
            frappe.msgprint("Cart is empty! Please select at least one item.");
            return;
        }

        const customer = {
            first_name: $('#first_name').val().trim(),
            middle_name: $('#middle_name').val().trim(),
            last_name: $('#last_name').val().trim(),
            email: $('#email').val().trim(),
            phone: $('#phone').val().trim(),
            address: $('#address').val().trim()
        };

        if (!customer.first_name || !customer.last_name || !customer.email || !customer.phone || !customer.address) {
            frappe.msgprint("Please fill in all required customer details.");
            return;
        }

        frappe.call({
            method: "medical_management.medical_management.page.medicare_pharmacy_pa.medicare_pharmacy_pa.place_order",
            args: {
                items: cart,
                customer_info: customer
            },
            callback: function (r) {
                if (r.message.status === "success") {
                    frappe.msgprint(`Sales Order <b>${r.message.sales_order}</b> placed successfully!`);
                    cart = [];
                    $('.item-checkbox').prop('checked', false);
                    $('.item-qty-input').val('1');
                    renderCart();
                } else {
                    frappe.msgprint("Failed to place order.");
                }
            }
        });
    });
};









// frappe.pages['medicare-pharmacy-pa'].on_page_load = function (wrapper) {
//     const page = frappe.ui.make_app_page({
//         parent: wrapper,
//         title: 'MediCare Pharmacy',
//         single_column: true
//     });

//     $(frappe.render_template("medicare_pharmacy_pa", {})).appendTo(page.body);

//     let cart = [];

//     function renderCart() {
//         const cartContainer = $('#cart-container');
//         const totalPriceContainer = $('#total-price');
//         cartContainer.empty();

//         if (cart.length === 0) {
//             cartContainer.html('<p class="empty-cart">No items in cart.</p>');
//             totalPriceContainer.text('Total: ₹0');
//             return;
//         }

//         let total = 0;
//         cart.forEach(item => {
//             const itemTotal = (item.standard_rate || 0) * (item.qty || 1);
//             total += itemTotal;
//             cartContainer.append(`
//                 <div class="cart-item">
//                     ${item.item_name} (Code: ${item.name}) — Qty: ${item.qty} 
//                     <br><small>₹${item.standard_rate} x ${item.qty} = ₹${itemTotal}</small>
//                 </div>
//             `);
//         });

//         totalPriceContainer.text(`Total: ₹${total}`);
//     }

//     frappe.call({
//         method: "medical_management.medical_management.page.medicare_pharmacy_pa.medicare_pharmacy_pa.get_all_items",
//         callback: function (r) {
//             if (r.message) {
//                 let medicineHTML = '';
//                 let otherHTML = '';

//                 r.message.forEach(item => {
//                     const card = `
//                         <div class="item-card">
//                             <div class="item-info">
//                                 <div class="item-name">${item.item_name}</div>
//                                 <div class="item-code">Code: ${item.name}</div>
//                                 <div class="item-rate">Rate in Rupees: ₹${item.standard_rate}</div>
//                             </div>
//                             <div style="display: flex; align-items: center; gap: 10px;">
//                                 <input type="number" min="1" value="1" class="item-qty-input" id="qty-${item.name}">
//                                 <input type="checkbox" class="item-checkbox" id="item-${item.name}" data-item='${JSON.stringify(item)}'>
//                             </div>
//                         </div>
//                     `;

//                     if (item.custom_is_medicine) {
//                         medicineHTML += card;
//                     } else {
//                         otherHTML += card;
//                     }
//                 });

//                 $('#medicine-items').html(medicineHTML || '<p>No medicines found.</p>');
//                 $('#other-items').html(otherHTML || '<p>No other items found.</p>');

//                 $('.item-checkbox').change(function () {
//                     const item = JSON.parse($(this).attr('data-item'));
//                     const qty = parseInt($(`#qty-${item.name}`).val()) || 1;

//                     if ($(this).is(':checked')) {
//                         item.qty = qty;
//                         if (!cart.find(i => i.name === item.name)) {
//                             cart.push(item);
//                         }
//                     } else {
//                         cart = cart.filter(i => i.name !== item.name);
//                     }
//                     renderCart();
//                 });

//                 $('.item-qty-input').on('input', function () {
//                     const itemCode = this.id.replace('qty-', '');
//                     const newQty = parseInt($(this).val()) || 1;

//                     const cartItem = cart.find(i => i.name === itemCode);
//                     if (cartItem) {
//                         cartItem.qty = newQty;
//                         renderCart();
//                     }
//                 });
//             } else {
//                 $('#medicine-items').html('<p>No medicines found.</p>');
//                 $('#other-items').html('<p>No other items found.</p>');
//             }
//         }
//     });

//     $(document).on('click', '#place-order-btn', function () {
//         if (cart.length === 0) {
//             frappe.msgprint("Cart is empty! Please select at least one item.");
//             return;
//         }

//         const customer = {
//             first_name: $('#first_name').val().trim(),
//             middle_name: $('#middle_name').val().trim(),
//             last_name: $('#last_name').val().trim(),
//             email: $('#email').val().trim(),
//             phone: $('#phone').val().trim(),
//             address: $('#address').val().trim()
//         };

//         if (!customer.first_name || !customer.last_name || !customer.email || !customer.phone || !customer.address) {
//             frappe.msgprint("Please fill in all required customer details.");
//             return;
//         }

//         frappe.call({
//             method: "medical_management.medical_management.page.medicare_pharmacy_pa.medicare_pharmacy_pa.place_order",
//             args: {
//                 items: cart,
//                 customer_info: customer
//             },
//             callback: function (r) {
//                 if (r.message.status === "success") {
//                     frappe.msgprint(`Sales Order <b>${r.message.sales_order}</b> placed successfully!`);
//                     cart = [];
//                     $('.item-checkbox').prop('checked', false);
//                     $('.item-qty-input').val('1');
//                     renderCart();
//                 } else {
//                     frappe.msgprint("Failed to place order.");
//                 }
//             }
//         });
//     });
// };



