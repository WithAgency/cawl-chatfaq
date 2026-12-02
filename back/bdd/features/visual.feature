@visual
Feature: Visual baselines

    Scenario: Login page
        When I am on the login page
        Then I should see the text "Welcome to ChatFAQ!"
        And the page should match the "login" snapshot

    Scenario: Empty dashboard
        Given I am logged in
        Then I should see "no sdks"
        And the page should match the "dashboard" snapshot

    Scenario: Knowledge base list
        Given I am logged in
        And a knowledge base named "Handbook" exists
        When I am on the data page
        Then I should see the text "Handbook"
        And the page should match the "data" snapshot

    Scenario: Knowledge base creation form
        Given I am logged in
        When I am on the data page
        And I choose to add Knowledge Base
        Then I should see the text "Save changes"
        And the page should match the "data-create" snapshot

    Scenario: Knowledge item tab
        Given I am logged in
        When I am on the data page
        And I open the "Knowledge Item" tab
        Then I should see the text "0 Knowledge Item"
        And the page should match the "data-knowledge-item" snapshot
        When I open the "created_date" calendar
        Then the page should match the "data-knowledge-item-calendar" snapshot

    Scenario: Knowledge item creation form
        Given I am logged in
        When I am on the data page
        And I open the "Knowledge Item" tab
        And I choose to add Knowledge Item
        Then I should see the text "Save changes"
        And the page should match the "data-knowledge-item-create" snapshot

    Scenario: Labeling page
        Given I am logged in
        And a conversation named "Billing question" from "visitor-42" exists
        When I am on the labeling page
        Then I should see the text "visitor-42"
        And the page should match the "labeling" snapshot
        When I open the "created_date" calendar
        Then the page should match the "labeling-calendar" snapshot

    Scenario: AI config page
        Given I am logged in
        And an LLM named "Answerer" exists
        When I am on the AI config page
        Then I should see the text "Answerer"
        And the page should match the "ai-config" snapshot

    Scenario: LLM creation form
        Given I am logged in
        When I am on the AI config page
        And I choose to add LLM
        Then I should see the text "Save changes"
        And the page should match the "ai-config-create" snapshot

    Scenario: Prompt tab
        Given I am logged in
        When I am on the AI config page
        And I open the "Prompt" tab
        Then I should see the text "0 Prompt"
        And the page should match the "ai-config-prompt" snapshot

    Scenario: Prompt creation form
        Given I am logged in
        When I am on the AI config page
        And I open the "Prompt" tab
        And I choose to add Prompt
        Then I should see the text "Save changes"
        And the page should match the "ai-config-prompt-create" snapshot

    Scenario: Generation tab
        Given I am logged in
        When I am on the AI config page
        And I open the "Generation" tab
        Then I should see the text "0 Generation"
        And the page should match the "ai-config-generation" snapshot

    Scenario: Generation creation form
        Given I am logged in
        When I am on the AI config page
        And I open the "Generation" tab
        And I choose to add Generation
        Then I should see the text "Save changes"
        And the page should match the "ai-config-generation-create" snapshot

    Scenario: Widget config page
        Given I am logged in
        And a widget named "Support" exists
        When I am on the widget config page
        Then I should see the text "Support"
        And the page should match the "widget-config" snapshot

    Scenario: Widget creation form
        Given I am logged in
        When I am on the widget config page
        And I choose to add Widget
        Then I should see the text "Save changes"
        And the page should match the "widget-config-create" snapshot

    Scenario: Theme tab
        Given I am logged in
        When I am on the widget config page
        And I open the "Theme" tab
        Then I should see the text "0 Theme"
        And the page should match the "widget-config-theme" snapshot

    Scenario: Theme creation form
        Given I am logged in
        When I am on the widget config page
        And I open the "Theme" tab
        And I choose to add Theme
        Then I should see the text "Save changes"
        And the page should match the "widget-config-theme-create" snapshot

    Scenario: Stats page
        Given I am logged in
        And a conversation named "Billing question" from "visitor-42" exists
        When I am on the stats page
        Then the stat "Total Conversations" should show "1"
        And the page should match the "stats" snapshot
        When I open the "created_date" calendar
        Then the page should match the "stats-calendar" snapshot

    Scenario: User management page
        Given I am logged in
        When I am on the user management page
        Then I should see the text "ada@chatfaq.test"
        And the page should match the "user-management" snapshot

    Scenario: User creation form
        Given I am logged in
        When I am on the user management page
        And I choose to add User
        Then I should see the text "User information"
        And the page should match the "user-management-create" snapshot

    Scenario: Group permissions tab
        Given I am logged in
        When I am on the user management page
        And I open the "Group Permissions" tab
        Then I should see the text "0 Group"
        And the page should match the "user-management-groups" snapshot

    Scenario: Group creation form
        Given I am logged in
        When I am on the user management page
        And I open the "Group Permissions" tab
        And I choose to add Group
        Then I should see the text "Save changes"
        And the page should match the "user-management-group-create" snapshot
