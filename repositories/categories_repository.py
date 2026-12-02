from models import db, Category, Issue


def get_categories_page(search='', page=1, per_page=10):
    query = Category.query
    if search:
        query = query.filter(db.or_(
            Category.name.ilike(f'%{search}%'),
            Category.description.ilike(f'%{search}%')
        ))
    return query.order_by(Category.name.asc()).paginate(
        page=page, per_page=per_page, error_out=False
    )


def get_category_by_id(category_id):
    return db.session.get(Category, category_id)


def get_category_by_name(name):
    return Category.query.filter(db.func.lower(Category.name) == name.lower()).first()


def count_issues_for_category(category_id):
    return Issue.query.filter_by(category_id=category_id).count()


def create_category(name, description):
    category = Category(name=name, description=description or None)
    db.session.add(category)
    db.session.commit()
    return category


def update_category(category, name, description):
    category.name = name
    category.description = description or None
    db.session.commit()
    return category


def delete_category(category):
    db.session.delete(category)
    db.session.commit()
