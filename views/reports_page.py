"""Reports management page."""

import streamlit as st

from services.report_service import ReportService


def render_reports_page(report_service: ReportService) -> None:
    """Render the reports management page."""
    st.title("Reports")
    st.markdown("View and download generated email reports.")

    reports = report_service.list_reports()

    if not reports:
        st.info("No reports generated yet. Compose or summarize emails to create reports.")
        return

    st.metric("Total Reports", len(reports))

    for report_path in reports:
        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
        with col1:
            st.text(report_path.name)
        with col2:
            size_kb = report_path.stat().st_size / 1024
            st.caption(f"{size_kb:.1f} KB")
        with col3:
            with open(report_path, "rb") as file_handle:
                st.download_button(
                    "Download",
                    data=file_handle.read(),
                    file_name=report_path.name,
                    key=f"dl_{report_path.name}",
                    use_container_width=True,
                )
        with col4:
            if st.button("Delete", key=f"del_{report_path.name}"):
                report_service.delete_report(report_path)
                st.rerun()

        st.markdown("---")
