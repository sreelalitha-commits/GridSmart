
def show_menu():
    print("\n" + "=" * 60)
    print("             GRIDSMART AI ASSISTANT")
    print("=" * 60)
    print("1. Complaint Classification")
    print("2. Multilingual Semantic Search")
    print("3. Related Complaint Detection")
    print("4. Location-Based Complaint Grouping")
    print("5. Asset Mapping Verification")
    print("6. Consumer Update Generator")
    print("7. Complaint Relationship Explanation")
    print("8. Run Classification Tests")
    print("0. Exit")
    print("=" * 60)


def run_classification():
    from complaint_classifier import classify_complaint

    description = input("\nEnter complaint description: ")
    result = classify_complaint(description)

    print("\nCLASSIFICATION RESULT")
    print("Complaint:", description)
    print("Predicted category:", result)


def run_semantic_search():
    from semantic_search import (
        load_complaints,
        load_model,
        create_search_index,
        search_complaints,
        display_results
    )

    query = input("\nEnter your search query: ")

    df = load_complaints()
    model = load_model()
    index = create_search_index(df, model)

    results = search_complaints(query, df, model, index)
    display_results(query, results)


def run_related_complaints():
    from related_complaints import (
        load_complaints,
        load_model,
        find_related_complaints,
        display_related
    )

    complaint_id = input("\nEnter complaint ID: ").strip().upper()

    df = load_complaints()
    model = load_model()

    results = find_related_complaints(
        complaint_id, df, model
    )

    display_related(complaint_id, results)


def run_location_grouping():
    from location_grouping import (
        load_complaints,
        group_complaints,
        display_clusters,
        find_unmapped_complaints,
        test_shared_landmark_scenario
    )

    df = load_complaints()
    clusters = group_complaints(df)

    display_clusters(clusters)

    unmapped = find_unmapped_complaints(df)

    print("\nMAPPING VERIFICATION")
    print("Complaints needing verification:", len(unmapped))

    test_shared_landmark_scenario(df, clusters)


def run_asset_mapping():
    from asset_mapping import (
        analyse_asset_mappings,
        display_results
    )

    results = analyse_asset_mappings()
    display_results(results)


def run_consumer_update():
    from consumer_updates import generate_consumer_update

    complaint_id = input(
        "\nEnter complaint ID (example CMP-112): "
    ).strip()

    if not complaint_id:
        complaint_id = "CMP-112"

    generate_consumer_update(complaint_id)


def run_relationship_explanation():
    from complaint_explanations import explain_relationship

    first_id = input("\nEnter first complaint ID: ").strip().upper()
    second_id = input("Enter second complaint ID: ").strip().upper()

    explain_relationship(first_id, second_id)


def run_classification_tests():
    from complaint_classifier import test_classification

    test_classification()


def main():
    print("\nWelcome to GridSmart!")
    print("Integrated AI and NLP modules are ready.")

    while True:
        show_menu()

        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                run_classification()

            elif choice == "2":
                run_semantic_search()

            elif choice == "3":
                run_related_complaints()

            elif choice == "4":
                run_location_grouping()

            elif choice == "5":
                run_asset_mapping()

            elif choice == "6":
                run_consumer_update()

            elif choice == "7":
                run_relationship_explanation()

            elif choice == "8":
                run_classification_tests()

            elif choice == "0":
                print("\nThank you for using GridSmart!")
                print("Exiting AI Assistant.")
                break

            else:
                print("\nInvalid option. Please select 0 to 8.")

        except Exception as error:
            print("\nAn error occurred:", error)
            print("Please check the module and dataset.")

        input("\nPress Enter to return to the main menu...")


if __name__ == "__main__":
    main()
